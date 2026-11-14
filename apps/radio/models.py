"""Доменна модель радіостанції (M у MVC)."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


def _require_text(field_name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name}: очікується непорожній рядок")


def _require_url(field_name: str, value: str) -> None:
    _require_text(field_name, value)
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"{field_name}: очікується абсолютний http(s)-URL, а не {value!r}")


@dataclass(frozen=True, slots=True)
class RadioStation:
    """Станція з ``data/radio.stations.json``. Аудіо бекенд не проксює."""

    id: str
    name: str
    country: str
    genre: str
    stream_url: str
    favicon: str | None = None

    def __post_init__(self) -> None:
        _require_text("id", self.id)
        _require_text("name", self.name)
        _require_text("country", self.country)
        _require_text("genre", self.genre)
        _require_url("stream_url", self.stream_url)
        if self.favicon is not None:
            _require_url("favicon", self.favicon)
