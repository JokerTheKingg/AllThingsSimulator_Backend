"""Службові ендпоінти: health, корінь API, OpenAPI, Swagger UI."""

from django.test import SimpleTestCase


class HealthApiTests(SimpleTestCase):
    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})

    def test_health_with_trailing_slash(self):
        self.assertEqual(self.client.get("/api/health/").status_code, 200)


class ApiRootTests(SimpleTestCase):
    def test_root_describes_api(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["name"], "AllThingsSimulator API")
        self.assertEqual(set(data["endpoints"]), {"tools", "radio", "health", "docs", "schema"})


class SchemaTests(SimpleTestCase):
    def test_openapi_schema_is_served(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("openapi", response.content.decode("utf-8"))

    def test_swagger_ui_is_served(self):
        response = self.client.get("/api/docs/")
        self.assertEqual(response.status_code, 200)

    def test_schema_contains_both_catalogs(self):
        body = self.client.get("/api/schema/").content.decode("utf-8")
        self.assertIn("/api/tools/", body)
        self.assertIn("/api/radio/stations/", body)
