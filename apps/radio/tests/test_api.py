"""Тести HTTP-контракту каталогу радіостанцій."""

from urllib.parse import urlparse

from django.test import SimpleTestCase


class RadioStationListTests(SimpleTestCase):
    def setUp(self):
        self.response = self.client.get("/api/radio/stations")
        self.data = self.response.json()

    def test_returns_bare_array_of_fifteen_stations(self):
        self.assertEqual(self.response.status_code, 200)
        self.assertTrue(self.response["Content-Type"].startswith("application/json"))
        self.assertIsInstance(self.data, list, "Фронт чекає голий масив")
        self.assertEqual(len(self.data), 15)

    def test_trailing_slash_does_not_redirect(self):
        response = self.client.get("/api/radio/stations/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get("Location"))
        self.assertEqual(len(response.json()), 15)

    def test_contract_fields_are_camel_case(self):
        for station in self.data:
            with self.subTest(id=station["id"]):
                self.assertIn("streamUrl", station)
                self.assertNotIn("stream_url", station)
                self.assertTrue({"id", "name", "country", "genre"} <= set(station))
                self.assertLessEqual(
                    set(station), {"id", "name", "country", "genre", "streamUrl", "favicon"}
                )

    def test_ids_are_unique(self):
        ids = [station["id"] for station in self.data]
        self.assertEqual(len(ids), len(set(ids)))

    def test_stream_urls_are_absolute_http(self):
        for station in self.data:
            with self.subTest(id=station["id"]):
                parsed = urlparse(station["streamUrl"])
                self.assertIn(parsed.scheme, {"http", "https"})
                self.assertTrue(parsed.netloc)

    def test_favicon_is_either_absent_or_absolute(self):
        for station in self.data:
            favicon = station.get("favicon")
            if favicon is not None:
                self.assertTrue(favicon.startswith(("http://", "https://")))


class RadioStationFilterTests(SimpleTestCase):
    def test_search_by_name(self):
        data = self.client.get("/api/radio/stations", {"search": "fip"}).json()
        self.assertEqual(len(data), 5)
        self.assertTrue(all("FIP" in station["name"] for station in data))

    def test_search_by_country(self):
        data = self.client.get("/api/radio/stations", {"search": "Франція"}).json()
        self.assertEqual(len(data), 6)

    def test_genre_filter(self):
        data = self.client.get("/api/radio/stations", {"genre": "Джаз"}).json()
        self.assertEqual({station["id"] for station in data}, {"fip-jazz", "swiss-jazz"})

    def test_genre_filter_is_case_insensitive(self):
        data = self.client.get("/api/radio/stations", {"genre": "джаз"}).json()
        self.assertEqual(len(data), 2)

    def test_unknown_genre_returns_empty_list(self):
        response = self.client.get("/api/radio/stations", {"genre": "Не існує"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_search_and_genre_are_combined(self):
        data = self.client.get(
            "/api/radio/stations", {"search": "Швейцарія", "genre": "Класика"}
        ).json()
        self.assertEqual([station["id"] for station in data], ["swiss-classic"])

    def test_search_by_city(self):
        kolomyia = self.client.get("/api/radio/stations", {"search": "Коломи"}).json()
        self.assertEqual({station["id"] for station in kolomyia}, {"syaivo", "rai-kolomyia"})
        verkhovyna = self.client.get("/api/radio/stations", {"search": "Верховина"}).json()
        self.assertEqual([station["id"] for station in verkhovyna], ["rai-verkhovyna"])

    def test_ukrainian_stations_are_in_catalog(self):
        data = self.client.get("/api/radio/stations", {"search": "Україна"}).json()
        self.assertEqual(len(data), 3)
        self.assertTrue(all(station["country"] == "Україна" for station in data))

    def test_blank_filters_are_ignored(self):
        data = self.client.get("/api/radio/stations", {"search": "", "genre": ""}).json()
        self.assertEqual(len(data), 15)

    def test_radio_endpoint_is_listed_in_api_root(self):
        root = self.client.get("/").json()
        self.assertIn("/api/radio/stations", root["endpoints"]["radio"])
