"""Доступ до довідника радіостанцій (JSON, без БД)."""

from __future__ import annotations

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from apps.common.datafiles import read_json_list

from .models import RadioStation

RADIO_DATA_PATH = Path(__file__).resolve().parent / "data" / "radio.stations.json"


def load_radio_stations(path: Path | str | None = None) -> tuple[RadioStation, ...]:
    """Прочитати, провалідувати й повернути станції в порядку файлу."""
    data_path = Path(path) if path is not None else RADIO_DATA_PATH
    raw_items = read_json_list(data_path, "Каталог радіостанцій")

    stations: list[RadioStation] = []
    seen: set[str] = set()

    for index, item in enumerate(raw_items, start=1):
        where = f"{data_path.name}, запис #{index}"
        if not isinstance(item, dict):
            raise ImproperlyConfigured(f"{where}: очікується об'єкт, а не {type(item).__name__}")

        try:
            station = RadioStation(
                id=item["id"],
                name=item["name"],
                country=item["country"],
                genre=item["genre"],
                stream_url=item["streamUrl"],
                favicon=item.get("favicon"),
            )
        except KeyError as error:
            raise ImproperlyConfigured(f"{where}: немає поля {error.args[0]!r}") from error
        except (TypeError, ValueError) as error:
            raise ImproperlyConfigured(f"{where}: {error}") from error

        if station.id in seen:
            raise ImproperlyConfigured(f"{where}: повторюється id {station.id!r}")
        seen.add(station.id)
        stations.append(station)

    return tuple(stations)


class RadioStationRepository:
    def __init__(self, path: Path | str | None = None) -> None:
        self._path = Path(path) if path is not None else RADIO_DATA_PATH
        self._stations: tuple[RadioStation, ...] | None = None

    @property
    def stations(self) -> tuple[RadioStation, ...]:
        if self._stations is None:
            self._stations = load_radio_stations(self._path)
        return self._stations

    def list(self, *, search: str | None = None, genre: str | None = None) -> list[RadioStation]:
        needle = (search or "").strip().casefold()
        genre_key = (genre or "").strip().casefold()
        result: list[RadioStation] = []

        for station in self.stations:
            if genre_key and station.genre.casefold() != genre_key:
                continue
            if needle:
                haystack = f"{station.name} {station.country} {station.genre}".casefold()
                if needle not in haystack:
                    continue
            result.append(station)

        return result
