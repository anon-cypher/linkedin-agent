"""Application entrypoint: configure env, build graph, run workflow."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from typing import Any

from dotenv import load_dotenv

from app.agents.factory import DeepAgentFactory
from app.config import Settings
from app.graph.workflow import build_app_graph
from app.state.state import AgentState
from app.tools.registry import build_default_registry
from app.utils.agent_trace import VerboseAgentCallbackHandler, _truncate as _truncate_state
from app.utils.logging import configure_logging, get_logger, log_event

_LOG = get_logger(__name__)


def initial_state(topic: str, *, human_feedback: str = "") -> AgentState:
    return {
        "topic": topic,
        "trend_summary": "",
        "keywords": [],
        "citations": [],
        "research_findings": [],
        "linkedin_posts": [],
        "carousel_slides": [],
        "review_score": 0.0,
        "review_feedback": "",
        "review_history": [],
        "revision_count": 0,
        "human_feedback": human_feedback,
        "export_metadata": {},
        "execution_traces": [],
    }


def _print_interrupt_help() -> None:
    sys.stderr.write(
        "Workflow paused before export (HITL). Resume with LangGraph "
        "`Command(resume=...)` using the same thread_id and checkpointer.\n"
    )


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    parser = argparse.ArgumentParser(description="LinkedIn deep-agent workflow")
    parser.add_argument("topic", nargs="?", default="Recent developments in AI", help="Seed topic")
    parser.add_argument("--human-feedback", default="", dest="human_feedback", help="Optional human notes")
    parser.add_argument("--thread-id", default="", help="LangGraph thread id (default: random UUID)")
    args = parser.parse_args(argv)

    configure_logging()
    settings = Settings()
    settings.apply_tracing_env()
    registry = build_default_registry(settings)
    agents = DeepAgentFactory(settings, registry)
    graph = build_app_graph(agents, settings)

    thread_id = args.thread_id or str(uuid.uuid4())
    trace_handler = VerboseAgentCallbackHandler(_LOG)
    config: dict[str, Any] = {
        "callbacks": [trace_handler],
        "configurable": {"thread_id": thread_id},
    }

    state = initial_state(args.topic, human_feedback=args.human_feedback)
    log_event(_LOG, event="invoke_start", thread_id=thread_id, topic=args.topic)
    log_event(
        _LOG,
        event="graph_input_state",
        thread_id=thread_id,
        state_preview=_truncate_state(json.dumps(state, default=str)),
    )

    result = graph.invoke(state, config)

    if result.get("__interrupt__"):
        log_event(_LOG, event="hitl_interrupt", thread_id=thread_id, interrupt=repr(result["__interrupt__"]))
        _print_interrupt_help()
        print(json.dumps({k: v for k, v in result.items() if k != "messages"}, default=str, indent=2))
        return 0

    log_event(_LOG, event="invoke_complete", thread_id=thread_id, export=result.get("export_metadata"))
    print(json.dumps(result, default=str, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
