from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text, Float
from sqlalchemy.sql import func
from app.db.database import Base


class CareerPreference(Base):
    __tablename__ = "career_preferences"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, unique=True, index=True)
    desired_roles = Column(JSON, default=list)
    domains = Column(JSON, default=list)
    work_preferences = Column(JSON, default=dict)


class ProfileCompleteness(Base):
    __tablename__ = "profile_completeness"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, unique=True, index=True)
    overall_completeness = Column(Float, nullable=False, default=0)
    categories = Column(JSON, nullable=False, default=dict)
    missing_fields = Column(JSON, nullable=False, default=list)
    weak_fields = Column(JSON, nullable=False, default=list)
    high_priority_gaps = Column(JSON, nullable=False, default=list)
    contradictory_fields = Column(JSON, nullable=False, default=list)
    insufficient_evidence = Column(JSON, nullable=False, default=list)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class CandidateEvidence(Base):
    __tablename__ = "candidate_evidence"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    source_type = Column(String, nullable=False)
    source_id = Column(String, nullable=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class GapQuestion(Base):
    __tablename__ = "gap_questions"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    field_name = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="open")
    created_at = Column(DateTime, server_default=func.now())


class GapAnswer(Base):
    __tablename__ = "gap_answers"
    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey("gap_questions.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class RoleRecommendation(Base):
    __tablename__ = "role_recommendations"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    role = Column(String, nullable=False)
    match_score = Column(Float, nullable=False)
    seniority = Column(String, nullable=False, default="Entry-Level")
    reasons = Column(JSON, nullable=False, default=list)
    evidence = Column(JSON, nullable=False, default=list)
    gaps = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, server_default=func.now())


class SelectedRole(Base):
    __tablename__ = "selected_roles"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    role = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    role = Column(String, nullable=False)
    competency = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    sequence = Column(Integer, nullable=False)
    status = Column(String, nullable=False, default="open")
    created_at = Column(DateTime, server_default=func.now())


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"
    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey("assessment_questions.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    answer = Column(Text, nullable=False)
    evaluation = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, server_default=func.now())


class CandidateBenchmark(Base):
    __tablename__ = "candidate_benchmarks"
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, index=True)
    role = Column(String, nullable=False)
    metrics = Column(JSON, nullable=False, default=dict)
    overall_readiness = Column(Float, nullable=False)
    readiness_level = Column(String, nullable=False)
    improvement_areas = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, server_default=func.now())
