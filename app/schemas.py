
from pydantic import BaseModel, Field
from typing import List


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        description="Natural-language procurement question"
    )


class AskResponse(BaseModel):
    question: str
    answer: str
    matched_suppliers: int
    evidence: List[dict]
    filters_applied: List[str]
