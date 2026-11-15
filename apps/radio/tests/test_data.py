"""Валідація JSON-довідника радіостанцій."""

import json
import tempfile
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from apps.radio.repositories import load_radio_stations

VALID_STATION = {
    "id": "test-station",
    "name": "Тестова станція",
    "country": "Україна",
    "genre": "Тест",
    "streamUrl": "https://example.com/stream.mp3",
}


class RadioDataTests(SimpleTestCase):
    def _load(self, items):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "radio.stations.json"
            path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
            return load_radio_stations(path)

    def test_valid_file_is_loaded(self):
        stations = self._load([VALID_STATION])
        self.assertEqual(stations[0].stream_url, VALID_STATION["streamUrl"])

    def test_shipped_catalog_is_valid(self):
        self.assertEqual(len(load_radio_stations()), 16)

    def test_missing_field_is_rejected(self):
        broken = dict(VALID_STATION)
        broken.pop("streamUrl")
        with self.assertRaisesMessage(ImproperlyConfigured, "streamUrl"):
            self._load([broken])

    def test_duplicate_id_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "повторюється id"):
            self._load([VALID_STATION, VALID_STATION])

    def test_invalid_stream_url_is_rejected(self):
        broken = {**VALID_STATION, "streamUrl": "not-a-url"}
        with self.assertRaisesMessage(ImproperlyConfigured, "stream_url"):
            self._load([broken])

    def test_invalid_favicon_url_is_rejected(self):
        broken = {**VALID_STATION, "favicon": "/favicon.ico"}
        with self.assertRaisesMessage(ImproperlyConfigured, "favicon"):
            self._load([broken])

    def test_non_array_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "JSON-масив"):
            self._load({"id": "one"})

    def test_empty_array_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "порожній"):
            self._load([])
