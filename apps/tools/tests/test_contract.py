"""Тести зафіксованого контракту з фронтендом.

Якщо тут щось упало — змінився JSON, який фронт не очікує.
"""

from django.test import SimpleTestCase

from .constants import (
    ACCENTS,
    CATEGORIES,
    CONTRACT_FIELDS,
    EXPECTED_SLUGS,
    ICONS,
    STATUSES,
)


class ContractTests(SimpleTestCase):
    def setUp(self):
        self.tools = self.client.get("/api/tools").json()
        self.by_slug = {tool["slug"]: tool for tool in self.tools}

    def test_exactly_contract_fields_and_no_internals(self):
        for tool in self.tools:
            with self.subTest(slug=tool["slug"]):
                self.assertEqual(set(tool), CONTRACT_FIELDS)
                self.assertNotIn("sort_order", tool)

    def test_slugs_are_the_agreed_eight(self):
        self.assertEqual([tool["slug"] for tool in self.tools], EXPECTED_SLUGS)

    def test_enum_values_are_closed_lists(self):
        for tool in self.tools:
            with self.subTest(slug=tool["slug"]):
                self.assertIn(tool["category"], CATEGORIES)
                self.assertIn(tool["accent"], ACCENTS)
                self.assertIn(tool["icon"], ICONS)
                self.assertIn(tool["status"], STATUSES)

    def test_all_tools_are_ready(self):
        self.assertEqual({tool["status"] for tool in self.tools}, {"ready"})

    def test_all_fields_are_non_empty_strings(self):
        for tool in self.tools:
            for field in CONTRACT_FIELDS:
                with self.subTest(slug=tool["slug"], field=field):
                    self.assertIsInstance(tool[field], str)
                    self.assertTrue(tool[field].strip())

    def test_detail_matches_list_item(self):
        detail = self.client.get("/api/tools/barometer").json()
        self.assertEqual(detail, self.by_slug["barometer"])

    def test_ukrainian_text_is_sent_as_utf8_not_escaped(self):
        response = self.client.get("/api/tools")
        body = response.content.decode("utf-8")
        self.assertIn("Лічильник Гейгера", body)
        self.assertNotIn("\\u041b", body)
