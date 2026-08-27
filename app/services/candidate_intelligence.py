from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.education import Education
from app.models.experience import Experience
from app.models.project import Project
from app.models.skill import Skill
from app.models.resume import Resume
from app.models.intelligence import (
    CareerPreference, ProfileCompleteness, CandidateEvidence, GapQuestion,
    GapAnswer, RoleRecommendation, SelectedRole, AssessmentQuestion,
    AssessmentAnswer, CandidateBenchmark,
)
from app.services.resume_extractor import ResumeExtractor

CRITERIA = {
    "identity": [("name", 30), ("email", 25), ("phone", 20), ("location", 25)],
    "education": [("degree", 35), ("institution", 35), ("specialization", 15), ("graduation_year", 15)],
    "experience": [("company", 25), ("role", 25), ("duration", 20), ("responsibilities", 30)],
    "projects": [("purpose", 25), ("contribution", 25), ("technologies", 25), ("outcome", 25)],
    "skills": [("technical_skills", 70), ("soft_skills", 30)],
    "career_preference": [("desired_roles", 60), ("domains", 20), ("work_preferences", 20)],
    "evidence": [("resume", 40), ("projects", 30), ("experience", 30)],
}

GAP_QUESTIONS = {
    "location": "What location are you currently based in, and what work arrangement do you prefer?",
    "degree": "What degree or highest level of education have you completed?",
    "specialization": "What was your education specialization or major?",
    "graduation_year": "What year did you graduate or expect to graduate?",
    "responsibilities": "What were your main responsibilities in your most relevant role?",
    "purpose": "What problem did your most relevant project solve?",
    "contribution": "What specifically did you contribute to that project?",
    "outcome": "What measurable result or outcome did the project produce?",
    "soft_skills": "Which communication, teamwork, or leadership strengths do you want represented in your profile?",
    "desired_roles": "Which job roles are you targeting next? Please name up to three.",
    "domains": "Which industries or domains interest you most?",
    "work_preferences": "What work preferences matter to you, such as remote, hybrid, or onsite?",
}


def _nonempty(value: Any) -> bool:
    return value is not None and value != "" and value != [] and value != {}


def profile_snapshot(db: Session, candidate_id: int) -> Dict[str, Any]:
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    resume = db.query(Resume).filter(Resume.candidate_id == candidate_id).order_by(Resume.created_at.desc()).first()
    education = db.query(Education).filter(Education.candidate_id == candidate_id).all()
    experience = db.query(Experience).filter(Experience.candidate_id == candidate_id).all()
    projects = db.query(Project).filter(Project.candidate_id == candidate_id).all()
    skills = db.query(Skill).filter(Skill.candidate_id == candidate_id).all()
    preference = db.query(CareerPreference).filter(CareerPreference.candidate_id == candidate_id).first()
    return {
        "candidate": {"id": candidate.id, "name": candidate.name, "email": candidate.email, "phone": candidate.phone, "location": candidate.location},
        "education": [{"degree": x.degree, "institution": x.institution, "specialization": x.specialization or x.field, "graduation_year": x.end_year} for x in education],
        "experience": [{"company": x.company, "role": x.role, "start_date": x.start_date, "end_date": x.end_date, "duration": x.duration, "responsibilities": x.description, "experience_level": x.experience_level} for x in experience],
        "projects": [{"name": x.project_name, "purpose": x.description, "contribution": x.description, "technologies": x.technologies, "outcome": x.outcome} for x in projects],
        "skills": [x.skill_name for x in skills],
        "career_preferences": {"desired_roles": preference.desired_roles, "domains": preference.domains, "work_preferences": preference.work_preferences} if preference else {"desired_roles": [], "domains": [], "work_preferences": {}},
        "resume_text": resume.raw_text if resume else "",
    }


def materialize_resume(db: Session, candidate_id: int, text: str) -> None:
    parsed = ResumeExtractor.extract_structured(text)
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if parsed.name and not candidate.name:
        candidate.name = parsed.name
    if parsed.email and not candidate.email:
        email = str(parsed.email)
        if not db.query(Candidate).filter(Candidate.email == email, Candidate.id != candidate_id).first():
            candidate.email = email
    if parsed.phone and not candidate.phone:
        candidate.phone = parsed.phone
    if parsed.location and not candidate.location:
        candidate.location = parsed.location
    for item in parsed.skills:
        if not db.query(Skill).filter(Skill.candidate_id == candidate_id, Skill.skill_name == item).first():
            db.add(Skill(candidate_id=candidate_id, skill_name=item))
    if parsed.education:
        for item in parsed.education:
            db.add(Education(candidate_id=candidate_id, degree=item.get("degree"), institution=item.get("institution"), field=item.get("field")))
    db.add(CandidateEvidence(candidate_id=candidate_id, source_type="resume", text=text[:10000]))
    db.commit()


def analyze_completeness(db: Session, candidate_id: int) -> Dict[str, Any]:
    profile = profile_snapshot(db, candidate_id)
    candidate = profile["candidate"]
    education = profile["education"]
    experience = profile["experience"]
    projects = profile["projects"]
    preferences = profile["career_preferences"]
    values = {
        "name": candidate["name"], "email": candidate["email"], "phone": candidate["phone"], "location": candidate["location"],
        "degree": education[0].get("degree") if education else None,
        "institution": education[0].get("institution") if education else None,
        "specialization": education[0].get("specialization") if education else None,
        "graduation_year": education[0].get("graduation_year") if education else None,
        "company": experience[0].get("company") if experience else None,
        "role": experience[0].get("role") if experience else None,
        "duration": experience[0].get("duration") if experience else None,
        "responsibilities": experience[0].get("responsibilities") if experience else None,
        "purpose": projects[0].get("purpose") if projects else None,
        "contribution": projects[0].get("contribution") if projects else None,
        "technologies": projects[0].get("technologies") if projects else None,
        "outcome": projects[0].get("outcome") if projects else None,
        "technical_skills": profile["skills"], "soft_skills": None,
        "desired_roles": preferences["desired_roles"], "domains": preferences["domains"], "work_preferences": preferences["work_preferences"],
        "resume": profile["resume_text"], "projects": projects, "experience": experience,
    }
    categories, missing, weak, insufficient_evidence = {}, [], [], []
    for category, fields in CRITERIA.items():
        total = sum(weight for field, weight in fields)
        earned = 0
        for field, weight in fields:
            value = values.get(field)
            if _nonempty(value):
                earned += weight
                if isinstance(value, str) and len(value.split()) < 3 and field not in {"name", "email", "phone"}:
                    weak.append(field)
                    insufficient_evidence.append(field)
            else:
                missing.append(field)
        categories[category] = round(earned * 100 / total, 1)
    high_priority = [field for field in missing if field in {"location", "responsibilities", "purpose", "contribution", "outcome", "desired_roles"}]
    result = {"overall_completeness": round(sum(categories.values()) / len(categories), 1), "categories": categories, "missing_fields": missing, "weak_fields": weak, "high_priority_gaps": high_priority, "contradictory_fields": [], "insufficient_evidence": insufficient_evidence}
    row = db.query(ProfileCompleteness).filter(ProfileCompleteness.candidate_id == candidate_id).first()
    if not row:
        row = ProfileCompleteness(candidate_id=candidate_id)
        db.add(row)
    row.overall_completeness, row.categories, row.missing_fields, row.weak_fields, row.high_priority_gaps = result["overall_completeness"], categories, missing, weak, high_priority
    row.contradictory_fields, row.insufficient_evidence = [], insufficient_evidence
    db.commit()
    return result


def index_candidate_resume(candidate_id: int, resume_id: int, text: str) -> int:
    try:
        from app.rag.chunker import Chunker
        from app.rag.embeddings import embed_documents
        from app.rag.qdrant_client import QdrantService
        chunks = Chunker.chunk_resume(text)
        vectors = embed_documents([item["text"] for item in chunks])
        points = [{"id": resume_id * 1000 + i, "vector": vector, "payload": {"candidate_id": candidate_id, "source_type": "resume", "source_id": str(resume_id), "section": chunk["section"], "text": chunk["text"]}} for i, (chunk, vector) in enumerate(zip(chunks, vectors))]
        QdrantService().upsert_resume_chunks(points)
        return len(points)
    except Exception:
        return 0


def answer_gap(db: Session, candidate_id: int, question: GapQuestion, answer: str) -> None:
    db.add(GapAnswer(question_id=question.id, candidate_id=candidate_id, answer=answer))
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    field = question.field_name
    if field in {"location"}:
        candidate.location = answer
    elif field in {"name", "email", "phone"} and not getattr(candidate, field):
        setattr(candidate, field, answer)
    elif field in {"desired_roles", "domains"}:
        pref = db.query(CareerPreference).filter(CareerPreference.candidate_id == candidate_id).first() or CareerPreference(candidate_id=candidate_id)
        if not pref.id:
            db.add(pref)
        setattr(pref, field, [x.strip() for x in answer.split(",") if x.strip()])
    elif field == "work_preferences":
        pref = db.query(CareerPreference).filter(CareerPreference.candidate_id == candidate_id).first() or CareerPreference(candidate_id=candidate_id)
        if not pref.id:
            db.add(pref)
        pref.work_preferences = {"description": answer}
    else:
        db.add(CandidateEvidence(candidate_id=candidate_id, source_type="gap_answer", source_id=str(question.id), text=f"{field}: {answer}"))
        if field in {"responsibilities", "duration", "role", "company"}:
            item = db.query(Experience).filter(Experience.candidate_id == candidate_id).first() or Experience(candidate_id=candidate_id)
            if not item.id: db.add(item)
            setattr(item, "description" if field == "responsibilities" else field, answer)
        elif field in {"purpose", "contribution", "outcome", "technologies"}:
            item = db.query(Project).filter(Project.candidate_id == candidate_id).first() or Project(candidate_id=candidate_id)
            if not item.id: db.add(item)
            setattr(item, "description" if field in {"purpose", "contribution"} else field, answer)
    question.status = "answered"
    db.commit()
