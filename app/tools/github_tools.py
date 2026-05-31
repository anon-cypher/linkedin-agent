"""GitHub repository search (optional token for higher rate limits)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from langchain_core.tools import tool


def build_github_search_tool(token: str | None) -> Any:
    @tool
    def github_repo_search(query: str) -> str:
        """Search GitHub repositories. You choose the query (e.g. language, topic)."""
        q = urllib.parse.quote(query)
        url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=5"
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return f"GitHub API error: {e.code} {e.reason}"
        items = data.get("items") or []
        slim = [
            {
                "full_name": it.get("full_name"),
                "description": (it.get("description") or "")[:500],
                "stars": it.get("stargazers_count"),
                "url": it.get("html_url"),
            }
            for it in items
        ]
        return json.dumps(slim)

    return github_repo_search
