from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.db.database import Base

class Question(Base):
    __tablename__ = 'questions'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    question_type = Column(String, nullable=True)
    question = Column(String, nullable=False)
    sequence = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
