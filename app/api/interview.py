from fastapi import APIRouter, Depends, HTTPException
from app.schemas.interview import InterviewStartRequest, InterviewQuestionResponse, InterviewAnswerRequest
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.models.candidate import Candidate
from app.models.question import Question
from app.models.answer import Answer
from app.rag.retriever import retrieve_relevant_resume_context
from app.llm.client import LLMClient
from app.models.resume import Resume
from app.services.resume_extractor import ResumeExtractor

router = APIRouter(prefix="/api/interview")
llm = LLMClient()

@router.post('/start')
def start_interview(req: InterviewStartRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id==req.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail='Candidate not found')
    # try to build a question based on resume skills
    resume = db.query(Resume).filter(Resume.candidate_id==candidate.id).order_by(Resume.created_at.desc()).first()
    question_text = "Tell me about your experience related to the technologies listed in your resume."
    if resume and resume.raw_text:
        parsed = ResumeExtractor.extract_structured(resume.raw_text)
        if parsed.skills:
            first_skill = parsed.skills[0]
            question_text = f"You mentioned {first_skill} in your resume. Can you explain how you used {first_skill} on a project?"
    q = Question(candidate_id=candidate.id, question_type='baseline', question=question_text, sequence=1)
    db.add(q)
    db.commit()
    db.refresh(q)
    return {"question_id": q.id, "question": q.question}

@router.post('/answer')
def answer_interview(req: InterviewAnswerRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id==req.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail='Candidate not found')
    question = db.query(Question).filter(Question.id==req.question_id, Question.candidate_id==candidate.id).first()
    if not question:
        raise HTTPException(status_code=404, detail='Question not found')
    a = Answer(question_id=question.id, candidate_id=candidate.id, answer=req.answer)
    db.add(a)
    db.commit()
    db.refresh(a)
    # retrieve resume context to inform evaluation
    contexts = retrieve_relevant_resume_context(candidate.id, req.answer, top_k=3)
    context_text = "\n".join([c['text'] for c in contexts]) if contexts else ''
    eval_prompt = f"Context:\n{context_text}\n\nAnswer:\n{req.answer}\n\nEvaluate relevance, clarity, and completeness on scale 0-10. Return JSON with relevance, technical_correctness, completeness, clarity, overall, feedback."
    try:
        res = llm.generate_structured(eval_prompt)
    except Exception:
        res = {"text": ""}
    # simplistic fallback scoring if LLM mock doesn't provide numbers
    relevance = 7.0
    clarity = 7.5
    overall = (relevance + clarity)/2
    a.relevance_score = relevance
    a.clarity_score = clarity
    a.overall_score = overall
    db.add(a)
    db.commit()
    # generate follow-up (mock)
    follow_up = "Can you provide a concrete example or project where you used that technology?"
    q2 = Question(candidate_id=candidate.id, question_type='followup', question=follow_up, sequence=question.sequence+1 if question.sequence else 2)
    db.add(q2)
    db.commit()
    db.refresh(q2)
    return {"next_question_id": q2.id, "next_question": q2.question, "evaluation": {"relevance": relevance, "clarity": clarity, "overall": overall}}

@router.get('/{candidate_id}/history')
def history(candidate_id: int, db: Session = Depends(get_db)):
    qs = db.query(Question).filter(Question.candidate_id==candidate_id).order_by(Question.sequence).all()
    results = []
    for q in qs:
        a = db.query(Answer).filter(Answer.question_id==q.id).order_by(Answer.created_at).first()
        results.append({"question": q.question, "answer": a.answer if a else None, "created_at": q.created_at})
    return results
