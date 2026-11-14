"""Тести HTTP-контракту каталогу інструментів. Бази даних немає — SimpleTestCase."""

from django.test import SimpleTestCase

from .constants import EXPECTED_SLUGS


class ToolListApiTests(SimpleTestCase):
    def test_returns_bare_array_of_eight_tools(self):
        response = self.client.get("/api/tools")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("application/json"))
        data = response.json()
        self.assertIsInstance(data, list, "Фронт чекає голий масив, а не обгортку")
        self.assertEqual(len(data), 8)

    def test_order_matches_catalog(self):
        data = self.client.get("/api/tools").json()
        self.assertEqual([tool["slug"] for tool in data], EXPECTED_SLUGS)

    def test_trailing_slash_does_not_redirect(self):
        response = self.client.get("/api/tools/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get("Location"))
        self.assertIsInstance(response.json(), list)


class ToolDetailApiTests(SimpleTestCase):
    def test_returns_single_tool(self):
        response = self.client.get("/api/tools/thermo")

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIsInstance(data, dict)
        self.assertEqual(data["slug"], "thermo")
        self.assertEqual(data["name"], "Термометр")
        self.assertEqual(data["status"], "ready")

    def test_trailing_slash_is_accepted(self):
        response = self.client.get("/api/tools/geiger/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["slug"], "geiger")

    def test_unknown_slug_returns_404(self):
        response = self.client.get("/api/tools/nope")
        self.assertEqual(response.status_code, 404)


class ToolFilterTests(SimpleTestCase):
    def test_filter_by_category(self):
        data = self.client.get("/api/tools", {"category": "Щоденні інструменти"}).json()
        self.assertEqual({tool["slug"] for tool in data}, {"ruler", "compass"})

    def test_filter_by_status(self):
        data = self.client.get("/api/tools", {"status": "ready"}).json()
        self.assertEqual(len(data), 8)
        self.assertTrue(all(tool["status"] == "ready" for tool in data))

    def test_filter_by_planned_status_is_empty(self):
        data = self.client.get("/api/tools", {"status": "planned"}).json()
        self.assertEqual(data, [])

    def test_search_by_slug(self):
        data = self.client.get("/api/tools", {"q": "compass"}).json()
        self.assertEqual([tool["slug"] for tool in data], ["compass"])

    def test_search_is_case_insensitive_for_ascii(self):
        data = self.client.get("/api/tools", {"q": "THERMO"}).json()
        self.assertEqual([tool["slug"] for tool in data], ["thermo"])

    def test_search_works_with_ukrainian_text(self):
        data = self.client.get("/api/tools", {"q": "компас"}).json()
        self.assertEqual([tool["slug"] for tool in data], ["compass"])

    def test_unknown_category_returns_400(self):
        # Одруківка в енумі не має тихо давати порожній масив.
        response = self.client.get("/api/tools", {"category": "Симулятор"})
        self.assertEqual(response.status_code, 400)

    def test_unknown_status_returns_400(self):
        response = self.client.get("/api/tools", {"status": "done"})
        self.assertEqual(response.status_code, 400)

    def test_blank_query_is_ignored(self):
        data = self.client.get("/api/tools", {"q": ""}).json()
        self.assertEqual(len(data), 8)
