from sqlalchemy import Column, Integer, ForeignKey, Float, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base

class Assessment(Base):
    __tablename__ = 'assessments'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    resume_score = Column(Float, nullable=True)
    qa_score = Column(Float, nullable=True)
    technical_score = Column(Float, nullable=True)
    final_score = Column(Float, nullable=True)
    technical_level = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
