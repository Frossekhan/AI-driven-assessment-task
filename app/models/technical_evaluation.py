from sqlalchemy import Column, Integer, String, ForeignKey, Text, Float
from sqlalchemy.sql import func
from app.db.database import Base

class TechnicalEvaluation(Base):
    __tablename__ = 'technical_evaluations'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    problem = Column(Text, nullable=False)
    candidate_solution = Column(Text, nullable=True)
    understanding_score = Column(Float, nullable=True)
    logic_score = Column(Float, nullable=True)
    correctness_score = Column(Float, nullable=True)
    efficiency_score = Column(Float, nullable=True)
    explanation_score = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)
