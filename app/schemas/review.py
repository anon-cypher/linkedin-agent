"""Reviewer structured output."""

from pydantic import BaseModel, Field


class ReviewOutput(BaseModel):
    score: float = Field(ge=0.0, le=10.0)
    feedback: str = ""
    must_fix: list[str] = Field(default_factory=list)
