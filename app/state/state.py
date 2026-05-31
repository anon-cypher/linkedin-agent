"""Workflow state carried through LangGraph."""

from typing import TypedDict


class AgentState(TypedDict):
    """Shared orchestration state (see architecture spec)."""

    topic: str
    trend_summary: str
    keywords: list[str]

    citations: list[dict]
    research_findings: list[dict]

    linkedin_posts: list[dict]
    carousel_slides: list[dict]

    review_score: float
    review_feedback: str
    review_history: list[dict]

    revision_count: int

    human_feedback: str

    export_metadata: dict

    execution_traces: list[dict]
