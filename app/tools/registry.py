"""Central tool registration — agents receive tools from here only."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from app.config import Settings
from app.tools.arxiv_tools import build_arxiv_search_tool
from app.tools.github_tools import build_github_search_tool
from app.tools.tavily_tools import build_tavily_search_tool


class ToolRegistry(Protocol):
    """Dependency inversion: graph/agents depend on this protocol."""

    def tools_for_trend(self) -> list[Any]: ...
    def tools_for_research(self) -> list[Any]: ...
    def tools_for_writer(self) -> list[Any]: ...
    def tools_for_carousel(self) -> list[Any]: ...
    def tools_for_reviewer(self) -> list[Any]: ...
    def all_tools(self) -> list[Any]: ...


@dataclass
class DefaultToolRegistry:
    """Builds LangChain tools from settings (no query strings embedded here)."""

    settings: Settings

    def tools_for_trend(self) -> list[Any]:
        if not self.settings.tavily_api_key:
            return []
        return [build_tavily_search_tool(self.settings.tavily_api_key)]

    def tools_for_research(self) -> list[Any]:
        tools: list[Any] = []
        if self.settings.tavily_api_key:
            tools.append(build_tavily_search_tool(self.settings.tavily_api_key))
        tools.append(build_arxiv_search_tool())
        tools.append(build_github_search_tool(self.settings.github_token))
        return tools

    def tools_for_writer(self) -> list[Any]:
        return []

    def tools_for_carousel(self) -> list[Any]:
        return []

    def tools_for_reviewer(self) -> list[Any]:
        return []

    def all_tools(self) -> list[Any]:
        """Flatten per-stage tool lists and drop duplicates (e.g. one Tavily instance)."""

        combined: list[Any] = []
        seen_names: set[str] = set()
        for batch in (
            self.tools_for_trend(),
            self.tools_for_research(),
            self.tools_for_writer(),
            self.tools_for_carousel(),
            self.tools_for_reviewer(),
        ):
            for tool in batch:
                name = getattr(tool, "name", None) or ""
                if name and name in seen_names:
                    continue
                if name:
                    seen_names.add(name)
                combined.append(tool)
        return combined


def build_default_registry(settings: Settings) -> DefaultToolRegistry:
    return DefaultToolRegistry(settings=settings)
