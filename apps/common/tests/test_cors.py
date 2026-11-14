"""CORS — щоб фронт із localhost:8443 міг читати відповіді.

Без цих заголовків fetch падає в catch -> null -> локальний каталог,
і здається, що бек «не працює».
"""

from django.test import SimpleTestCase

ALLOWED_ORIGIN = "http://localhost:8443"

API_PATHS = (
    "/api/tools",
    "/api/tools/thermo",
    "/api/radio/stations",
    "/api/health",
)


class CorsTests(SimpleTestCase):
    def test_allowed_origin_receives_cors_header(self):
        response = self.client.get("/api/tools", HTTP_ORIGIN=ALLOWED_ORIGIN)

        self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)

    def test_preflight_for_get_and_accept_is_allowed(self):
        response = self.client.options(
            "/api/tools",
            HTTP_ORIGIN=ALLOWED_ORIGIN,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="accept",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)
        self.assertIn("GET", response["Access-Control-Allow-Methods"])
        self.assertIn("accept", response["Access-Control-Allow-Headers"].lower())

    def test_unknown_origin_gets_no_cors_header(self):
        response = self.client.get("/api/tools", HTTP_ORIGIN="https://evil.example")

        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_frontend_origin_works_for_every_endpoint(self):
        for path in API_PATHS:
            with self.subTest(path=path):
                response = self.client.get(path, HTTP_ORIGIN=ALLOWED_ORIGIN)
                self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)

    def test_second_allowed_origin(self):
        origin = "http://127.0.0.1:5173"
        response = self.client.get("/api/radio/stations", HTTP_ORIGIN=origin)
        self.assertEqual(response["Access-Control-Allow-Origin"], origin)
