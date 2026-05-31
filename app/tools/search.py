"""Tavily web search — LLM supplies queries (no hardcoded queries in app code)."""

from __future__ import annotations

import json

from langchain_core.tools import tool

_TOOL_JSON_LIMIT = 4000


def build_tavily_search(api_key: str):
    from tavily import TavilyClient

    client = TavilyClient(api_key=api_key)

    @tool
    def tavily_search(query: str) -> str:
        """Search the web for recent AI news and discussions. Use short queries; call at most twice per run."""
        result = client.search(query, max_results=3)
        return json.dumps(result, default=str)[:_TOOL_JSON_LIMIT]

    return tavily_search
