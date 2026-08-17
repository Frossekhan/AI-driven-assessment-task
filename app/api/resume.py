from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from app.services.resume_parser import ResumeParser
from app.services.resume_extractor import ResumeExtractor
from app.db.session import get_db
from app.models.resume import Resume
from app.models.candidate import Candidate
from app.db.database import Base, engine
from sqlalchemy.orm import Session
from app.core.config import settings
from pathlib import Path
import shutil
import os

router = APIRouter(prefix="/api/resumes")

@router.post('/upload')
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are supported')
    UPLOAD_DIR = settings.UPLOAD_DIR
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{int(os.times()[4]*1000)}_{os.path.basename(file.filename)}"
    dest = UPLOAD_DIR / safe_name
    with open(dest, 'wb') as f:
        shutil.copyfileobj(file.file, f)
    # parse
    try:
        text = ResumeParser.extract_text(str(dest))
    except Exception as e:
        raise HTTPException(status_code=500, detail='Failed to parse PDF')
    # create candidate stub
    candidate = Candidate(name=None)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    resume = Resume(candidate_id=candidate.id, filename=file.filename, file_path=str(dest), raw_text=text)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    structured = ResumeExtractor.extract_structured(text)
    return {"resume_id": resume.id, "candidate_id": candidate.id, "filename": resume.filename, "text_length": len(text), "status": "parsed", "structured": structured.dict()}

@router.get('/{resume_id}')
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    r = db.query(Resume).filter(Resume.id==resume_id).first()
    if not r:
        raise HTTPException(status_code=404, detail='Resume not found')
    return {"id": r.id, "candidate_id": r.candidate_id, "filename": r.filename, "text_length": len(r.raw_text or "")}
