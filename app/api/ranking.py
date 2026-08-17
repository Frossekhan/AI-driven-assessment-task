from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.models.candidate import Candidate
from app.rag.embeddings import embed_text
from app.rag.qdrant_client import QdrantService

router = APIRouter(prefix='/api/ranking')

class RankingReq(BaseModel):
    job_description: str

@router.post('/')
def rank_candidates(req: RankingReq, db: Session = Depends(get_db)):
    # naive: embed job desc and compute cosine similarity with resume embeddings stored in qdrant
    q = QdrantService()
    job_vec = embed_text(req.job_description)
    # search top candidates
    res = q.search_similar(job_vec, top_k=10)
    ranks = []
    for r in res:
        payload = r.payload
        ranks.append({"candidate_id": payload.get('candidate_id'), "candidate_name": payload.get('candidate_name'), "similarity_score": r.score})
    return ranks
