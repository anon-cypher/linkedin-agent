"""Build ChatOpenRouter and a single pipeline deep agent (see Deep Agents docs)."""

from __future__ import annotations

from typing import Any, Literal, cast

from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langchain_openrouter import ChatOpenRouter

from app.config import Settings
from app.prompts.templates import UNIFIED_SYSTEM_PROMPT
from app.schemas.carousel import CarouselOutput
from app.schemas.pipeline_turn import PipelineTurnOutput
from app.schemas.posts import WriterOutput
from app.schemas.research import ResearchOutput
from app.schemas.review import ReviewOutput
from app.schemas.trend import TrendOutput
from app.tools.registry import ToolRegistry
from app.utils.agent_trace import _truncate as _truncate_prompt
from app.utils.logging import get_logger, log_event

PipelineStep = Literal["trend", "research", "writer", "carousel", "reviewer"]

_LOG = get_logger(__name__)


def build_chat_model(settings: Settings) -> ChatOpenRouter:
    kwargs: dict[str, Any] = {
        "model": settings.openrouter_model,
        "api_key": settings.openrouter_api_key,
        "base_url": settings.openrouter_base_url,
        "max_tokens": settings.openrouter_max_tokens,
    }
    if settings.openrouter_http_referer:
        kwargs["app_url"] = settings.openrouter_http_referer
    if settings.openrouter_app_name:
        kwargs["app_title"] = settings.openrouter_app_name
    return ChatOpenRouter(**kwargs)


class DeepAgentFactory:
    """One compiled deep agent; each run_* call is a single turn with a step-tagged user message."""

    def __init__(self, settings: Settings, registry: ToolRegistry) -> None:
        self._llm = build_chat_model(settings)
        self._agent = create_deep_agent(
            model=self._llm,
            tools=registry.all_tools(),
            system_prompt=UNIFIED_SYSTEM_PROMPT,
            response_format=PipelineTurnOutput,
            name="linkedin_pipeline",
        )

    def _invoke_step(
        self,
        user_text: str,
        step: PipelineStep,
        config: RunnableConfig | None = None,
    ) -> Any:
        log_event(
            _LOG,
            event="deep_agent_turn",
            step=step,
            user_prompt=_truncate_prompt(user_text),
        )
        result: dict[str, Any] = self._agent.invoke(
            {"messages": [{"role": "user", "content": user_text}]},
            config,
        )
        raw = result.get("structured_response")
        if raw is None:
            raise RuntimeError("Deep agent finished without structured_response")
        turn = raw if isinstance(raw, PipelineTurnOutput) else PipelineTurnOutput.model_validate(raw)
        payload = getattr(turn, step)
        if payload is None:
            raise RuntimeError(f"Expected structured branch {step!r}; got {turn.model_dump(exclude_none=True)}")
        return payload

    def run_trend(self, user_text: str, config: RunnableConfig | None = None) -> TrendOutput:
        return cast(TrendOutput, self._invoke_step(user_text, "trend", config))

    def run_research(self, user_text: str, config: RunnableConfig | None = None) -> ResearchOutput:
        return cast(ResearchOutput, self._invoke_step(user_text, "research", config))

    def run_writer(self, user_text: str, config: RunnableConfig | None = None) -> WriterOutput:
        return cast(WriterOutput, self._invoke_step(user_text, "writer", config))

    def run_carousel(self, user_text: str, config: RunnableConfig | None = None) -> CarouselOutput:
        return cast(CarouselOutput, self._invoke_step(user_text, "carousel", config))

    def run_reviewer(self, user_text: str, config: RunnableConfig | None = None) -> ReviewOutput:
        return cast(ReviewOutput, self._invoke_step(user_text, "reviewer", config))
