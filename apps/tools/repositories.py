"""Шар доступу до даних.

Джерело — ``data/tools.json``. Уся робота з файлом і пошук живуть тут, тож
сервіси й контролери не знають, звідки беруться дані. Якщо колись з'явиться
справжня БД, зміниться лише цей клас — в'юхи й тести контракту залишаться.
"""

from __future__ import annotations

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from apps.common.datafiles import read_json_list

from .models import Tool

TOOLS_DATA_PATH = Path(__file__).resolve().parent / "data" / "tools.json"


def load_tools(path: Path | str | None = None) -> tuple[Tool, ...]:
    """Прочитати, провалідувати й відсортувати каталог інструментів."""
    data_path = Path(path) if path is not None else TOOLS_DATA_PATH
    raw_items = read_json_list(data_path, "Каталог інструментів")

    tools: list[Tool] = []
    seen: set[str] = set()

    for index, item in enumerate(raw_items, start=1):
        where = f"{data_path.name}, запис #{index}"
        if not isinstance(item, dict):
            raise ImproperlyConfigured(f"{where}: очікується об'єкт, а не {type(item).__name__}")

        try:
            tool = Tool(
                slug=item["slug"],
                name=item["name"],
                category=item["category"],
                description=item["description"],
                meta=item["meta"],
                accent=item["accent"],
                icon=item["icon"],
                status=item["status"],
                sort_order=item.get("sort_order", 0),
            )
        except KeyError as error:
            raise ImproperlyConfigured(f"{where}: немає поля {error.args[0]!r}") from error
        except (TypeError, ValueError) as error:
            raise ImproperlyConfigured(f"{where}: {error}") from error

        if tool.slug in seen:
            raise ImproperlyConfigured(f"{where}: повторюється slug {tool.slug!r}")
        seen.add(tool.slug)
        tools.append(tool)

    return tuple(sorted(tools, key=lambda tool: (tool.sort_order, tool.slug)))


class ToolRepository:
    def __init__(self, path: Path | str | None = None) -> None:
        self._path = Path(path) if path is not None else TOOLS_DATA_PATH
        self._tools: tuple[Tool, ...] | None = None

    @property
    def tools(self) -> tuple[Tool, ...]:
        """Ліниве завантаження: файл читається один раз на процес."""
        if self._tools is None:
            self._tools = load_tools(self._path)
        return self._tools

    def list(
        self,
        *,
        category: str | None = None,
        status: str | None = None,
        query: str | None = None,
    ) -> list[Tool]:
        needle = (query or "").strip().casefold()
        result: list[Tool] = []

        for tool in self.tools:
            if category and tool.category != category:
                continue
            if status and tool.status != status:
                continue
            if needle:
                haystack = f"{tool.name} {tool.description} {tool.slug}".casefold()
                if needle not in haystack:
                    continue
            result.append(tool)

        return result

    def get_by_slug(self, slug: str) -> Tool | None:
        return next((tool for tool in self.tools if tool.slug == slug), None)
