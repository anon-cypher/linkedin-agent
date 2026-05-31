"""Pydantic models for research structured output."""

from pydantic import BaseModel, Field


class ResearchOutput(BaseModel):
    """Structured synthesis from the research deep agent."""

    technical_summary: str = Field(description="Technical synthesis")
    key_insights: list[str] = Field(default_factory=list)
    benchmarks: list[str] = Field(default_factory=list)
    github_repositories: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)
    credibility_notes: list[str] = Field(default_factory=list)
