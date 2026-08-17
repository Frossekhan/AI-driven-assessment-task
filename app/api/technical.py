from fastapi import APIRouter, Depends, HTTPException
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.models.candidate import Candidate
from app.models.technical_evaluation import TechnicalEvaluation
from pydantic import BaseModel

router = APIRouter(prefix='/api/technical')

class TechStartReq(BaseModel):
    candidate_id: int

class TechAnswerReq(BaseModel):
    candidate_id: int
    problem_id: int
    solution: str

@router.post('/start')
def start_technical(req: TechStartReq, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id==req.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail='Candidate not found')
    # generate simple problem based on skills - mocked
    problem = "Design a REST API endpoint in FastAPI to create and retrieve resources. Describe path, methods, and validation."
    te = TechnicalEvaluation(candidate_id=candidate.id, problem=problem)
    db.add(te)
    db.commit()
    db.refresh(te)
    return {"problem_id": te.id, "problem": problem}

@router.post('/answer')
def answer_technical(req: TechAnswerReq, db: Session = Depends(get_db)):
    te = db.query(TechnicalEvaluation).filter(TechnicalEvaluation.id==req.problem_id, TechnicalEvaluation.candidate_id==req.candidate_id).first()
    if not te:
        raise HTTPException(status_code=404, detail='Problem not found')
    te.candidate_solution = req.solution
    # naive scoring based on length
    understanding = min(10.0, max(0.0, len(req.solution.split())/20))
    logic = 7.0
    correctness = 6.0
    efficiency = 6.0
    explanation = 7.0
    overall = (understanding + logic + correctness + efficiency + explanation)/5.0
    te.understanding_score = understanding
    te.logic_score = logic
    te.correctness_score = correctness
    te.efficiency_score = efficiency
    te.explanation_score = explanation
    te.overall_score = overall
    db.add(te)
    db.commit()
    return {"scores": {"understanding": understanding, "logic": logic, "correctness": correctness, "efficiency": efficiency, "explanation": explanation, "overall": overall}}
