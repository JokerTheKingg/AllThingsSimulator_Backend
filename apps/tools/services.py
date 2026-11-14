"""Бізнес-логіка каталогу інструментів."""

from __future__ import annotations

from rest_framework.exceptions import NotFound

from .models import Tool
from .repositories import ToolRepository


class ToolCatalogService:
    def __init__(self, repository: ToolRepository | None = None) -> None:
        self.repository = repository or ToolRepository()

    def list_tools(
        self,
        *,
        category: str | None = None,
        status: str | None = None,
        query: str | None = None,
    ) -> list[Tool]:
        return self.repository.list(category=category, status=status, query=query)

    def get_tool(self, slug: str) -> Tool:
        tool = self.repository.get_by_slug(slug)
        if tool is None:
            raise NotFound("Інструмент не знайдено.")
        return tool


tool_catalog = ToolCatalogService()
