"""Verbose LangChain callbacks for LLM input/output, tool runs, and chain boundaries."""

from __future__ import annotations

import json
import logging
from typing import Any
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import BaseMessage
from langchain_core.outputs import LLMResult

from app.utils.logging import log_event

_MAX_TEXT = 24_000


def _truncate(text: str, limit: int = _MAX_TEXT) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"... [truncated, total_chars={len(text)}]"


def _message_line(msg: BaseMessage) -> str:
    role = msg.__class__.__name__
    content = msg.content
    if isinstance(content, str):
        body = content
    else:
        body = json.dumps(content, default=str)
    return f"{role}: {_truncate(body, 8000)}"


def _serialize_chat_inputs(messages: list[list[BaseMessage]]) -> str:
    lines: list[str] = []
    for batch in messages:
        for msg in batch:
            lines.append(_message_line(msg))
    return _truncate("\n".join(lines))


def _tool_name(serialized: dict[str, Any]) -> str:
    if not serialized:
        return "unknown"
    if serialized.get("name"):
        return str(serialized["name"])
    kwargs = serialized.get("kwargs") or {}
    if kwargs.get("name"):
        return str(kwargs["name"])
    id_ = serialized.get("id")
    if isinstance(id_, list) and id_:
        return str(id_[-1])
    return str(id_) if id_ else "unknown"


def _llm_output_preview(response: LLMResult) -> tuple[str, dict[str, Any] | None]:
    parts: list[str] = []
    for gen_list in response.generations:
        for gen in gen_list:
            msg = getattr(gen, "message", None)
            if msg is not None:
                parts.append(_message_line(msg))
            elif getattr(gen, "text", None):
                parts.append(str(gen.text))
    usage = None
    if response.llm_output and isinstance(response.llm_output, dict):
        usage = response.llm_output.get("token_usage")
    return _truncate("\n---\n".join(parts) if parts else "(no text)"), usage


class VerboseAgentCallbackHandler(BaseCallbackHandler):
    """Logs prompts, model completions, tool I/O, and chain spans for deep agents / LangGraph."""

    def __init__(self, logger: logging.Logger) -> None:
        super().__init__()
        self._log = logger

    def on_chain_start(
        self,
        serialized: dict[str, Any],
        inputs: dict[str, Any],
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        name = _tool_name(serialized) if serialized else "chain"
        try:
            inputs_preview = _truncate(json.dumps(inputs, default=str))
        except TypeError:
            inputs_preview = _truncate(repr(inputs))
        log_event(
            self._log,
            event="chain_start",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            chain=name,
            inputs_preview=inputs_preview,
        )

    def on_chain_end(
        self,
        outputs: dict[str, Any],
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        **kwargs: Any,
    ) -> Any:
        try:
            out_preview = _truncate(json.dumps(outputs, default=str))
        except TypeError:
            out_preview = _truncate(repr(outputs))
        log_event(
            self._log,
            event="chain_end",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            outputs_preview=out_preview,
        )

    def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[BaseMessage]],
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        model = (serialized or {}).get("kwargs", {}).get("model_name") or (serialized or {}).get("name") or "chat_model"
        prompt_block = _serialize_chat_inputs(messages)
        log_event(
            self._log,
            event="llm_prompt",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            model=str(model),
            prompt=prompt_block,
        )

    def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        **kwargs: Any,
    ) -> Any:
        preview, usage = _llm_output_preview(response)
        log_event(
            self._log,
            event="llm_completion",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            output=preview,
            token_usage=usage,
        )

    def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> Any:
        log_event(
            self._log,
            event="llm_error",
            run_id=str(run_id),
            error=str(error),
        )

    def on_llm_new_token(
        self,
        token: str,
        *,
        chunk: Any = None,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> Any:
        if token:
            log_event(
                self._log,
                event="llm_token",
                run_id=str(run_id),
                token=token[:500],
            )

    def on_tool_start(
        self,
        serialized: dict[str, Any],
        input_str: str,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        inputs: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        name = _tool_name(serialized)
        line = f"# Tool call: {name}"
        tool_input = input_str or (json.dumps(inputs, default=str) if inputs else "")
        log_event(
            self._log,
            event="tool_start",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            tool_call_line=line,
            tool=name,
            tool_input=_truncate(tool_input, 12_000),
        )

    def on_tool_end(
        self,
        output: Any,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> Any:
        out_str = output if isinstance(output, str) else json.dumps(output, default=str)
        log_event(
            self._log,
            event="tool_end",
            run_id=str(run_id),
            parent_run_id=str(parent_run_id) if parent_run_id else None,
            tool_output=_truncate(out_str, 12_000),
        )

    def on_tool_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> Any:
        log_event(
            self._log,
            event="tool_error",
            run_id=str(run_id),
            error=str(error),
        )

    def on_text(
        self,
        text: str,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> Any:
        if text.strip():
            log_event(
                self._log,
                event="agent_text",
                run_id=str(run_id),
                text=_truncate(text, 8000),
            )
