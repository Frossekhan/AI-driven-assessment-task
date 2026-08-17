from fastapi import APIRouter, Depends, HTTPException
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.models.candidate import Candidate
from app.models.assessment import Assessment
from app.models.resume import Resume
from app.models.answer import Answer
from app.models.technical_evaluation import TechnicalEvaluation

router = APIRouter(prefix='/api/assessment')

@router.get('/{candidate_id}')
def get_assessment(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id==candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail='Candidate not found')
    # simple aggregations
    resume = db.query(Resume).filter(Resume.candidate_id==candidate_id).first()
    resume_score = 6.5 if resume and resume.raw_text and len(resume.raw_text)>200 else 4.0
    answers = db.query(Answer).filter(Answer.candidate_id==candidate_id).all()
    qa_score = sum([a.overall_score or 0 for a in answers]) / max(1, len(answers))
    techs = db.query(TechnicalEvaluation).filter(TechnicalEvaluation.candidate_id==candidate_id).all()
    technical_score = sum([t.overall_score or 0 for t in techs]) / max(1, len(techs))
    final = (resume_score*0.2) + (qa_score*0.3) + (technical_score*0.5)
    level = 'Needs Improvement'
    if final>=8.5:
        level='Advanced'
    elif final>=7.0:
        level='Intermediate'
    elif final>=5.0:
        level='Beginner'
    return {"resume_score": resume_score, "qa_score": qa_score, "technical_score": technical_score, "final_score": final, "level": level}
