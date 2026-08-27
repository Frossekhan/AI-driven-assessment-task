from pydantic import BaseModel, Field


class GapQuestionResponse(BaseModel):
    question: str = Field(min_length=1)
    target_field: str = Field(min_length=1)
    reason: str = "Improve profile evidence"
    priority: str = "high"


class AnswerEvaluation(BaseModel):
    correctness: float = Field(ge=0, le=10)
    conceptual_clarity: float = Field(ge=0, le=10)
    technical_depth: float = Field(ge=0, le=10)
    practical_ability: float = Field(ge=0, le=10)
    problem_solving: float = Field(ge=0, le=10)
    communication: float = Field(ge=0, le=10)
    confidence: float = Field(ge=0, le=10)
    evidence_strength: float = Field(ge=0, le=10)
    strengths: list[str] = []
    weaknesses: list[str] = []
    feedback: str = ""
    next_difficulty: str = "BASIC"


class RoleRecommendationResponse(BaseModel):
    role: str
    match_score: float = Field(ge=0, le=100)
    seniority: str = "Entry-Level"
    reasons: list[str] = []
    evidence: list[str] = []
    gaps: list[str] = []