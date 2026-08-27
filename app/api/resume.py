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
from app.core.security import get_optional_candidate
from app.services.candidate_intelligence import materialize_resume, index_candidate_resume

router = APIRouter(prefix="/api/resumes")

@router.post('/upload')
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db), authenticated_candidate: Candidate = Depends(get_optional_candidate)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are supported')
    if not file.filename or len(file.filename) > 255:
        raise HTTPException(status_code=400, detail='Invalid filename')
    UPLOAD_DIR = settings.UPLOAD_DIR
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{int(os.times()[4]*1000)}_{os.path.basename(file.filename)}"
    dest = UPLOAD_DIR / safe_name
    total = 0
    with open(dest, 'wb') as f:
        while chunk := file.file.read(1024 * 1024):
            total += len(chunk)
            if total > settings.MAX_UPLOAD_BYTES:
                dest.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail='Resume exceeds the maximum upload size')
            f.write(chunk)
    # parse
    try:
        text = ResumeParser.extract_text(str(dest))
    except Exception as e:
        raise HTTPException(status_code=500, detail='Failed to parse PDF')
    candidate = authenticated_candidate
    if not candidate:
        candidate = Candidate(name=None)
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
    resume = Resume(candidate_id=candidate.id, filename=file.filename, file_path=str(dest), raw_text=text)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    structured = ResumeExtractor.extract_structured(text)
    materialize_resume(db, candidate.id, text)
    index_candidate_resume(candidate.id, resume.id, text)
    return {"resume_id": resume.id, "candidate_id": candidate.id, "filename": resume.filename, "text_length": len(text), "status": "parsed", "structured": structured.model_dump()}

@router.get('/{resume_id}')
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    r = db.query(Resume).filter(Resume.id==resume_id).first()
    if not r:
        raise HTTPException(status_code=404, detail='Resume not found')
    return {"id": r.id, "candidate_id": r.candidate_id, "filename": r.filename, "text_length": len(r.raw_text or "")}
