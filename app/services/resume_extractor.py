import re
from app.schemas.resume import ResumeParsed
from typing import List

class ResumeExtractor:
    EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+")
    PHONE_RE = re.compile(r"\+?\d[\d\s\-]{6,}\d")
    LOCATION_RE = re.compile(r"(?i)(?:location|address)\s*[:\-]\s*([^\n|]+)")
    SECTION_RE = re.compile(r"(?im)^\s*(summary|education|experience|work experience|employment|skills|projects|certifications|achievements|activities)\s*[:\-]?\s*$")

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
        location_match = ResumeExtractor.LOCATION_RE.search(text)
        education = []
        experience = []
        skills = []
        projects = []
        # naive skills extraction
        skills_section = re.search(r"(?is)skills\s*[:\n](.*?)(?=^\s*(?:summary|education|experience|work experience|employment|projects|certifications|achievements|activities)\s*[:\-]?\s*$|\Z)", text, re.MULTILINE)
        if skills_section:
            skills = [s.strip() for s in re.split(r"[,\n]", skills_section.group(1)) if s.strip()]
        categories = {"programming_languages": [], "frameworks": [], "databases": [], "tools": [], "cloud": [], "ai_ml": [], "other": []}
        known_categories = {
            "programming_languages": {"python", "java", "javascript", "typescript", "c", "c++", "go", "rust"},
            "frameworks": {"fastapi", "django", "flask", "react", "angular", "spring"},
            "databases": {"postgresql", "mysql", "sqlite", "mongodb", "redis", "sql"},
            "tools": {"git", "docker", "pytest", "linux", "jenkins"},
            "cloud": {"aws", "azure", "gcp", "kubernetes"},
            "ai_ml": {"machine learning", "tensorflow", "pytorch", "scikit-learn", "nlp"},
        }
        for skill in skills:
            lowered = skill.lower()
            category = next((key for key, terms in known_categories.items() if lowered in terms), "other")
            categories[category].append(skill)
        sections = {match.group(1).lower(): [] for match in ResumeExtractor.SECTION_RE.finditer(text)}
        matches = list(ResumeExtractor.SECTION_RE.finditer(text))
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            sections[match.group(1).lower()] = text[match.end():end].strip().splitlines()
        certifications = [line.strip(" -•") for line in sections.get("certifications", []) if line.strip()]
        achievements = [line.strip(" -•") for line in sections.get("achievements", []) + sections.get("activities", []) if line.strip()]
        return ResumeParsed(
            name=name,
            email=email_match.group(0) if email_match else None,
            phone=phone_match.group(0) if phone_match else None,
            location=location_match.group(1).strip() if location_match else None,
            education=education,
            experience=experience,
            skills=skills,
            skill_categories=categories,
            projects=projects,
            certifications=certifications,
            achievements=achievements,
            github=None,
            linkedin=None,
        )
