"""Pydantic models for trend scout structured output."""

from pydantic import BaseModel, Field


class TrendOutput(BaseModel):
    """Structured result from the trend deep agent."""

    topic: str = Field(description="Primary topic to pursue")
    trend_summary: str = Field(description="Concise trend narrative")
    keywords: list[str] = Field(description="Keywords for downstream research", default_factory=list)
