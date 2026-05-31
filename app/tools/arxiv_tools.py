"""arXiv search tool."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.tools import tool


def build_arxiv_search_tool() -> Any:
    import arxiv

    @tool
    def arxiv_search(query: str) -> str:
        """Search arXiv for papers. You choose the query and interpret results."""
        client = arxiv.Client()
        search = arxiv.Search(query=query, max_results=5)
        papers = [
            {
                "title": r.title,
                "summary": (r.summary or "")[:1500],
                "pdf_url": r.pdf_url,
                "published": str(r.published),
            }
            for r in client.results(search)
        ]
        return json.dumps(papers, default=str)

    return arxiv_search
