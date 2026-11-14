"""Застосунок ``common``: health check, корінь API, читання JSON-довідників."""

from django.apps import AppConfig


class CommonConfig(AppConfig):
    name = "apps.common"
    verbose_name = "Спільне"
