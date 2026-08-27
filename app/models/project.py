from sqlalchemy import Column, Integer, String, ForeignKey, Text
from app.db.database import Base

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    project_name = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    technologies = Column(String, nullable=True)
    outcome = Column(Text, nullable=True)
