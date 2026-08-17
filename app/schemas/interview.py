from pydantic import BaseModel
from typing import Optional

class InterviewStartRequest(BaseModel):
    candidate_id: int

class InterviewQuestionResponse(BaseModel):
    question_id: int
    question: str

class InterviewAnswerRequest(BaseModel):
    candidate_id: int
    question_id: int
    answer: str

class InterviewHistoryItem(BaseModel):
    question: str
    answer: Optional[str]
    created_at: Optional[str]
