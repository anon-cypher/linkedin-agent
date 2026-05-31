"""Conditional edges after reviewer."""

from typing import Literal

from app.state.state import AgentState

REVIEW_THRESHOLD = 8.0
MAX_REVISIONS = 2


def route_after_review(state: AgentState) -> Literal["retry", "export"]:
    """Route back to writer at most twice when quality bar is not met."""

    if state["review_score"] < REVIEW_THRESHOLD and state["revision_count"] < MAX_REVISIONS:
        return "retry"
    return "export"
