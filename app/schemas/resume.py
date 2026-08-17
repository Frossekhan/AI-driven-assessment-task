from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class ResumeUploadResponse(BaseModel):
    resume_id: int
    filename: str
    text_length: int
    status: str

class ResumeParsed(BaseModel):
    name: Optional[str]
    email: Optional[EmailStr]
    phone: Optional[str]
    education: List[dict] = []
    experience: List[dict] = []
    skills: List[str] = []
    projects: List[dict] = []
    certifications: List[str] = []
    github: Optional[str] = None
    linkedin: Optional[str] = None
