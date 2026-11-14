"""Валідація JSON-довідника інструментів — без бази даних і без HTTP."""

import json
import tempfile
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from apps.tools.repositories import load_tools

VALID_TOOL = {
    "slug": "test-tool",
    "name": "Тестовий інструмент",
    "category": "Експерименти",
    "description": "Опис",
    "meta": "—",
    "accent": "red",
    "icon": "ruler",
    "status": "ready",
    "sort_order": 10,
}


class ToolDataTests(SimpleTestCase):
    def _load(self, items):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tools.json"
            path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
            return load_tools(path)

    def test_valid_file_is_loaded_and_sorted(self):
        second = {**VALID_TOOL, "slug": "second", "sort_order": 20}
        first = {**VALID_TOOL, "slug": "first", "sort_order": 5}

        tools = self._load([second, first])

        self.assertEqual([tool.slug for tool in tools], ["first", "second"])

    def test_shipped_catalog_is_valid(self):
        tools = load_tools()
        self.assertEqual(len(tools), 8)

    def test_enum_typo_is_rejected(self):
        broken = {**VALID_TOOL, "category": "Симулятор"}  # треба «Симулятори»
        with self.assertRaisesMessage(ImproperlyConfigured, "category"):
            self._load([broken])

    def test_missing_field_is_rejected(self):
        broken = dict(VALID_TOOL)
        broken.pop("meta")
        with self.assertRaisesMessage(ImproperlyConfigured, "meta"):
            self._load([broken])

    def test_duplicate_slug_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "повторюється slug"):
            self._load([VALID_TOOL, VALID_TOOL])

    def test_non_array_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "JSON-масив"):
            self._load({"slug": "one"})

    def test_empty_array_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "порожній"):
            self._load([])

    def test_broken_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tools.json"
            path.write_text("{not json", encoding="utf-8")

            with self.assertRaisesMessage(ImproperlyConfigured, "невалідний JSON"):
                load_tools(path)

    def test_negative_sort_order_is_rejected(self):
        broken = {**VALID_TOOL, "sort_order": -1}
        with self.assertRaisesMessage(ImproperlyConfigured, "sort_order"):
            self._load([broken])
