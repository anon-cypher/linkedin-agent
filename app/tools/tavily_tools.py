"""Tavily search tool — LLM supplies queries (no hardcoded queries in app logic)."""

from __future__ import annotations

import json

from langchain_core.tools import tool


def build_tavily_search_tool(api_key: str):
    from tavily import TavilyClient

    client: TavilyClient = TavilyClient(api_key=api_key)

    @tool
    def tavily_search(query: str) -> str:
        """Search the public web for news, trends, and discussions. You choose the query."""
        result = client.search(query, max_results=5)
        return json.dumps(result, default=str)[:12000]

    return tavily_search
