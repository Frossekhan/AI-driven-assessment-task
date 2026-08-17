import re
from app.schemas.resume import ResumeParsed
from typing import List

class ResumeExtractor:
    EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+")
    PHONE_RE = re.compile(r"\+?\d[\d\s\-]{6,}\d")

    @staticmethod
    def extract_structured(text: str) -> ResumeParsed:
        email_match = ResumeExtractor.EMAIL_RE.search(text)
        phone_match = ResumeExtractor.PHONE_RE.search(text)
        name = None
        # Simple heuristic: first non-empty line
        for line in text.splitlines():
            s = line.strip()
            if s:
                name = s
                break
        education = []
        experience = []
        skills = []
        projects = []
        # naive skills extraction
        skills_section = re.search(r"(?i)skills[:\n]([\s\S]{0,200})", text)
        if skills_section:
            skills = [s.strip() for s in re.split(r"[,\n]", skills_section.group(1)) if s.strip()]
        return ResumeParsed(
            name=name,
            email=email_match.group(0) if email_match else None,
            phone=phone_match.group(0) if phone_match else None,
            education=education,
            experience=experience,
            skills=skills,
            projects=projects,
            certifications=[],
            github=None,
            linkedin=None,
        )
