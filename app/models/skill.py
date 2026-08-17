from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.database import Base

class Skill(Base):
    __tablename__ = 'skills'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    skill_name = Column(String, nullable=False)
