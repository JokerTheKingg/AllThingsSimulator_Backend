"""Бізнес-логіка каталогу радіостанцій."""

from __future__ import annotations

from .models import RadioStation
from .repositories import RadioStationRepository


class RadioCatalogService:
    def __init__(self, repository: RadioStationRepository | None = None) -> None:
        self.repository = repository or RadioStationRepository()

    def list_stations(
        self,
        *,
        search: str | None = None,
        genre: str | None = None,
    ) -> list[RadioStation]:
        return self.repository.list(search=search, genre=genre)


radio_catalog = RadioCatalogService()
