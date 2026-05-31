"""Format user-side context for deep agents."""

import json

from app.state.state import AgentState


def _active_step(step: str) -> str:
    return (
        f"# ACTIVE STEP\n"
        f"Execute **{step}** only. Structured output must populate **{step}** "
        "and set every other top-level branch to null.\n\n"
    )


def trend_user_message(state: AgentState) -> str:
    return (
        _active_step("trend")
        + f"""# CURRENT CONTEXT
Seed topic: {state["topic"]}

# TASK
Discover the winning topic and return structured trend fields only.
"""
    )


def research_user_message(state: AgentState) -> str:
    return (
        _active_step("research")
        + f"""# CURRENT CONTEXT
Topic: {state["topic"]}
Trend summary: {state["trend_summary"]}
Keywords: {", ".join(state["keywords"]) or "(none)"}
Reviewer feedback: {state["review_feedback"] or "(none)"}
Human feedback: {state["human_feedback"] or "(none)"}
Revision count: {state["revision_count"]}

# TASK
Research deeply and return structured synthesis only.
"""
    )


def writer_user_message(state: AgentState) -> str:
    posts_preview = json.dumps(state["linkedin_posts"], indent=2)[:8000]
    return (
        _active_step("writer")
        + f"""# CURRENT CONTEXT
Topic: {state["topic"]}
Trend summary: {state["trend_summary"]}
Research JSON: {json.dumps(state["research_findings"], indent=2)[:8000]}
Reviewer feedback: {state["review_feedback"] or "(none)"}
Human feedback: {state["human_feedback"] or "(none)"}
Revision count: {state["revision_count"]}
Previous posts (if any): {posts_preview}

# TASK
Write exactly five variants per schema. Improve if feedback is present.
"""
    )


def carousel_user_message(state: AgentState) -> str:
    return (
        _active_step("carousel")
        + f"""# CURRENT CONTEXT
Topic: {state["topic"]}
Trend summary: {state["trend_summary"]}
Research JSON: {json.dumps(state["research_findings"], indent=2)[:6000]}
Posts JSON: {json.dumps(state["linkedin_posts"], indent=2)[:6000]}

# TASK
Design 7–8 carousel slides per schema.
"""
    )


def reviewer_user_message(state: AgentState) -> str:
    return (
        _active_step("reviewer")
        + f"""# CURRENT CONTEXT
Topic: {state["topic"]}
Posts JSON: {json.dumps(state["linkedin_posts"], indent=2)[:8000]}
Carousel JSON: {json.dumps(state["carousel_slides"], indent=2)[:6000]}

# TASK
Score and critique the bundle.
"""
    )
