from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.database import Base

class Education(Base):
    __tablename__ = 'educations'
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    degree = Column(String, nullable=True)
    institution = Column(String, nullable=True)
    field = Column(String, nullable=True)
    specialization = Column(String, nullable=True)
    start_year = Column(String, nullable=True)
    end_year = Column(String, nullable=True)
