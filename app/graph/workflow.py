"""LangGraph orchestration around deep-agent stages."""

from __future__ import annotations

import time
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from app.agents.factory import DeepAgentFactory
from app.config import Settings
from app.exports.canva_csv import write_carousel_csv
from app.exports.google_docs import export_bundle_to_google_doc
from app.graph.checkpoints import build_memory_checkpointer
from app.graph.routing import route_after_review
from app.prompts import context as ctx_prompts
from app.state.state import AgentState
from app.utils.logging import get_logger, log_event

_LOG = get_logger(__name__)


def _trace(state: AgentState, node: str, status: str, latency_ms: float, **extra: Any) -> list[dict]:
    traces = list(state["execution_traces"])
    row = {"node": node, "status": status, "latency_ms": latency_ms, **extra}
    traces.append(row)
    return traces


class WorkflowNodes:
    """Single-responsibility node functions (orchestration only, reasoning in deep agents)."""

    def __init__(self, agents: DeepAgentFactory, settings: Settings) -> None:
        self._agents = agents
        self._settings = settings

    def trend_scout(self, state: AgentState, config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        out = self._agents.run_trend(ctx_prompts.trend_user_message(state), config)
        ms = (time.perf_counter() - t0) * 1000
        log_event(_LOG, node="trend_scout", status="ok", latency_ms=round(ms, 2))
        return {
            "topic": out.topic,
            "trend_summary": out.trend_summary,
            "keywords": out.keywords,
            "execution_traces": _trace(state, "trend_scout", "ok", ms),
        }

    def research(self, state: AgentState, config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        out = self._agents.run_research(ctx_prompts.research_user_message(state), config)
        ms = (time.perf_counter() - t0) * 1000
        findings = [out.model_dump()]
        citations = [{"url": u} for u in out.source_urls]
        log_event(_LOG, node="research", status="ok", latency_ms=round(ms, 2))
        return {
            "research_findings": findings,
            "citations": citations,
            "execution_traces": _trace(state, "research", "ok", ms),
        }

    def writer(self, state: AgentState, config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        out = self._agents.run_writer(ctx_prompts.writer_user_message(state), config)
        ms = (time.perf_counter() - t0) * 1000
        posts = [v.model_dump() for v in out.variants]
        log_event(_LOG, node="writer", status="ok", latency_ms=round(ms, 2))
        return {
            "linkedin_posts": posts,
            "execution_traces": _trace(state, "writer", "ok", ms),
        }

    def carousel_designer(self, state: AgentState, config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        out = self._agents.run_carousel(ctx_prompts.carousel_user_message(state), config)
        ms = (time.perf_counter() - t0) * 1000
        slides = [s.model_dump() for s in out.slides]
        log_event(_LOG, node="carousel_designer", status="ok", latency_ms=round(ms, 2))
        return {
            "carousel_slides": slides,
            "execution_traces": _trace(state, "carousel_designer", "ok", ms),
        }

    def reviewer(self, state: AgentState, config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        out = self._agents.run_reviewer(ctx_prompts.reviewer_user_message(state), config)
        ms = (time.perf_counter() - t0) * 1000
        hist = list(state["review_history"])
        hist.append(
            {
                "score": out.score,
                "feedback": out.feedback,
                "must_fix": out.must_fix,
            }
        )
        log_event(_LOG, node="reviewer", status="ok", latency_ms=round(ms, 2), review_score=out.score)
        return {
            "review_score": out.score,
            "review_feedback": out.feedback,
            "review_history": hist,
            "execution_traces": _trace(state, "reviewer", "ok", ms, review_score=out.score),
        }

    def prepare_retry(self, state: AgentState, _config: RunnableConfig) -> dict[str, Any]:
        n = state["revision_count"] + 1
        log_event(_LOG, node="prepare_retry", status="ok", revision_count=n)
        return {
            "revision_count": n,
            "execution_traces": _trace(state, "prepare_retry", "ok", 0.0, revision_count=n),
        }

    def exporter(self, state: AgentState, _config: RunnableConfig) -> dict[str, Any]:
        t0 = time.perf_counter()
        export_dir = self._settings.export_dir
        export_dir.mkdir(parents=True, exist_ok=True)
        csv_path = export_dir / "carousel_export.csv"
        write_carousel_csv(state["carousel_slides"], csv_path)
        doc_meta = export_bundle_to_google_doc(state, self._settings)
        ms = (time.perf_counter() - t0) * 1000
        meta = {
            "carousel_csv": str(csv_path.resolve()),
            "google_doc": doc_meta,
        }
        log_event(_LOG, node="exporter", status="ok", latency_ms=round(ms, 2), **meta)
        return {
            "export_metadata": meta,
            "execution_traces": _trace(state, "exporter", "ok", ms),
        }


def build_app_graph(agents: DeepAgentFactory, settings: Settings) -> Any:
    """Compile LangGraph workflow with HITL pause before export."""

    nodes = WorkflowNodes(agents, settings)
    g = StateGraph(AgentState)
    g.add_node("trend_scout", nodes.trend_scout)
    g.add_node("research", nodes.research)
    g.add_node("writer", nodes.writer)
    g.add_node("carousel_designer", nodes.carousel_designer)
    g.add_node("reviewer", nodes.reviewer)
    g.add_node("prepare_retry", nodes.prepare_retry)
    g.add_node("exporter", nodes.exporter)

    g.add_edge(START, "trend_scout")
    g.add_edge("trend_scout", "research")
    g.add_edge("research", "writer")
    g.add_edge("writer", "carousel_designer")
    g.add_edge("carousel_designer", "reviewer")
    g.add_conditional_edges(
        "reviewer",
        route_after_review,
        {"retry": "prepare_retry", "export": "exporter"},
    )
    g.add_edge("prepare_retry", "writer")
    g.add_edge("exporter", END)

    return g.compile(
        checkpointer=build_memory_checkpointer(),
        interrupt_before=["exporter"],
    )
