from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.candidate import Candidate

router = APIRouter(prefix="/api/auth", tags=["authentication"])

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str | None = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register", status_code=201)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(Candidate).filter(Candidate.email == str(req.email)).first():
        raise HTTPException(status_code=409, detail="Email is already registered")
    candidate = Candidate(email=str(req.email), name=req.name, password_hash=hash_password(req.password))
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return {"candidate_id": candidate.id, "email": candidate.email, "access_token": create_access_token(candidate.id), "token_type": "bearer"}

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.email == str(req.email)).first()
    if not candidate or not candidate.password_hash or not verify_password(req.password, candidate.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"candidate_id": candidate.id, "access_token": create_access_token(candidate.id), "token_type": "bearer"}
