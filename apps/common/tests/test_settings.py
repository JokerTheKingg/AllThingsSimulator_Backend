"""Гарантії архітектури: проєкт справді працює без бази даних.

Ці тести захищають головну вимогу — жодного ORM, міграцій та адмінки.
Якщо хтось поверне SQLite або ``django.contrib.admin``, тут буде червоно.
"""

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import Resolver404, resolve
from rest_framework.renderers import JSONRenderer
from rest_framework.settings import api_settings


class NoDatabaseTests(SimpleTestCase):
    def test_no_database_backend_is_configured(self):
        # Під час тестів Django підставляє dummy-бекенд і порожній alias
        # 'default', тому перевіряємо, що справжнього сховища немає.
        for alias, config in settings.DATABASES.items():
            with self.subTest(alias=alias):
                self.assertIn(
                    config.get("ENGINE"),
                    (None, "django.db.backends.dummy"),
                    "Справжній бекенд БД не має бути налаштований",
                )
                self.assertFalse(config.get("NAME"))

    def test_no_migrations_and_no_sqlite_file(self):
        root = Path(settings.BASE_DIR)
        self.assertFalse((root / "db.sqlite3").exists())
        self.assertFalse((root / "apps" / "tools" / "migrations").exists())

    def test_no_contrib_apps_that_need_database(self):
        installed = set(settings.INSTALLED_APPS)
        for app in (
            "django.contrib.admin",
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "django.contrib.sessions",
            "django.contrib.messages",
            "django.contrib.staticfiles",
        ):
            with self.subTest(app=app):
                self.assertNotIn(app, installed)

    def test_no_admin_route(self):
        with self.assertRaises(Resolver404):
            resolve("/admin/")

    def test_drf_does_not_pretend_to_have_a_user(self):
        self.assertIsNone(api_settings.UNAUTHENTICATED_USER)

    def test_only_json_renderer(self):
        self.assertEqual(api_settings.DEFAULT_RENDERER_CLASSES, [JSONRenderer])
