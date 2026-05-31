"""Structured output for the single-pass LinkedIn post generator."""

from pydantic import BaseModel, Field


class LinkedInPost(BaseModel):
    hook: str
    body: str
    cta: str


class PostsResult(BaseModel):
    """Three humorous variants for an Indian tech audience."""

    topic_summary: str = Field(description="One-line topic angle for the posts")
    posts: list[LinkedInPost] = Field(
        description="Exactly three LinkedIn post variants",
        min_length=3,
        max_length=3,
    )
