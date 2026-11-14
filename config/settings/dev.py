"""Локальна розробка: DEBUG=True, жодних обов'язкових змінних.

Бази даних немає, тому нічого не мігрується й не сіється — сервер стартує
одразу після ``manage.py runserver``.
"""

from .base import *  # noqa: F403
from .base import env_list

DEBUG = True

# testserver — для Django-тестів, решта — для runserver із телефона в LAN.
ALLOWED_HOSTS = env_list(
    "DJANGO_ALLOWED_HOSTS",
    ("localhost", "127.0.0.1", "[::1]", "testserver"),
)
