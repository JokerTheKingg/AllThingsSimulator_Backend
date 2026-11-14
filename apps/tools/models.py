"""Доменна модель каталогу (M у MVC).

Це звичайний датаклас, не Django-модель: бази даних у проєкті немає.
Інваріанти перевіряються в ``__post_init__``, тому невалідний запис не може
народитися навіть із JSON-файлу.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .enums import ToolAccent, ToolCategory, ToolIcon, ToolStatus

_SLUG_RE = re.compile(r"^[-a-z0-9_]+$")


@dataclass(frozen=True, slots=True)
class Tool:
    """Один інструмент каталогу. Поля = контракт із фронтом."""

    slug: str
    name: str
    category: ToolCategory
    description: str
    meta: str
    accent: ToolAccent
    icon: ToolIcon
    status: ToolStatus = ToolStatus.PLANNED
    sort_order: int = 0

    def __post_init__(self) -> None:
        for field_name in ("slug", "name", "description", "meta"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name}: очікується непорожній рядок")

        if not _SLUG_RE.fullmatch(self.slug):
            raise ValueError("slug: лише малі латинські літери, цифри, '-' або '_'")

        for field_name, enum in (
            ("category", ToolCategory),
            ("accent", ToolAccent),
            ("icon", ToolIcon),
            ("status", ToolStatus),
        ):
            raw = getattr(self, field_name)
            if isinstance(raw, enum):
                continue
            try:
                object.__setattr__(self, field_name, enum(raw))
            except ValueError as error:
                allowed = ", ".join(enum.values)
                raise ValueError(f"{field_name}: {raw!r} не входить у [{allowed}]") from error

        if isinstance(self.sort_order, bool) or not isinstance(self.sort_order, int):
            raise ValueError("sort_order: очікується ціле число")
        if self.sort_order < 0:
            raise ValueError("sort_order: не може бути від'ємним")
