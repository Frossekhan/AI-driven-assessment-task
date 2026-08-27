from sqlalchemy import Column, Integer, String, ForeignKey, Text
from app.db.database import Base

class Experience(Base):
    __tablename__ = 'experiences'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    company = Column(String, nullable=True)
    role = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    start_date = Column(String, nullable=True)
    end_date = Column(String, nullable=True)
    duration = Column(String, nullable=True)
    experience_level = Column(String, nullable=True)
