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
    location: Optional[str] = None
    education: List[dict] = []
    experience: List[dict] = []
    skills: List[str] = []
    skill_categories: dict = {}
    projects: List[dict] = []
    certifications: List[str] = []
    achievements: List[str] = []
    github: Optional[str] = None
    linkedin: Optional[str] = None
