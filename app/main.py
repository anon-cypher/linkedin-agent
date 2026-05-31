"""
LinkedIn humor post generator (Indian tech audience).

Run:
  python -m venv .venv && .venv/bin/pip install -r requirements.txt
  cp .env.example .env   # set OPENROUTER_API_KEY, optional TAVILY_API_KEY
  .venv/bin/python -m app.main "AI agents in Indian startups"
  .venv/bin/python -m app.main --verbose "your topic"

Output: JSON on stdout and exports/posts.json
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from deepagents import create_deep_agent
from langchain_openrouter import ChatOpenRouter

from app.config import Settings
from app.schemas.posts import PostsResult
from app.tools.search import build_tavily_search

SYSTEM_PROMPT = """You write LinkedIn posts for an Indian tech audience in Hinglish.

Rules:
- Humor/sarcasm only about AI hype, "we must add AI", influencers, tutorial overload, fake innovation.
- Relatable India context (IT, managers, family, chai, traffic) — respectful, no slurs or politics.
- Use tavily_search at most 2 times with short queries, then stop searching.
- Output exactly 3 posts: hook, body, cta. Under 280 words per body.
- No hashtag spam. One emoji max per post optional.

Return structured JSON matching the schema."""


def build_user_message(seed_topic: str) -> str:
    return (
        f"Seed topic: {seed_topic}\n\n"
        "Optional: use tavily_search up to 2 times for fresh AI hype context, then write 3 distinct humorous posts."
    )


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


def run_agent(seed_topic: str, *, verbose: bool = False) -> PostsResult:
    settings = Settings()
    settings.apply_tracing_env()

    tools: list[Any] = []
    if settings.tavily_api_key:
        tools.append(build_tavily_search(settings.tavily_api_key))
    else:
        logging.warning("TAVILY_API_KEY not set — running without web search")

    agent = create_deep_agent(
        model=build_chat_model(settings),
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        response_format=PostsResult,
        name="linkedin_humor_posts",
        debug=True
    )

    if verbose:
        logging.info("Invoking agent for topic: %s", seed_topic)
        logging.info("User message:\n%s", build_user_message(seed_topic))

    result: dict[str, Any] = agent.invoke(
        {"messages": [{"role": "user", "content": build_user_message(seed_topic)}]}
    )
    raw = result.get("structured_response")
    if raw is None:
        raise RuntimeError("Agent finished without structured_response")
    if isinstance(raw, PostsResult):
        return raw
    return PostsResult.model_validate(raw)


def save_result(result: PostsResult, settings: Settings) -> Path:
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    path = settings.export_dir / "posts.json"
    path.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Generate humorous LinkedIn posts (India / AI hype)")
    parser.add_argument("topic", nargs="?", default="AI hype in Indian tech", help="Seed topic")
    parser.add_argument("--verbose", action="store_true", help="Log prompts to stderr")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(message)s",
    )

    try:
        result = run_agent(args.topic, verbose=args.verbose)
    except Exception as exc:
        logging.error("Run failed: %s", exc)
        return 1

    settings = Settings()
    out_path = save_result(result, settings)
    payload = result.model_dump()
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    logging.warning("Saved %s", out_path.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
