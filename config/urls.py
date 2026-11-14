"""Кореневі маршрути API."""

from django.urls import include, path

urlpatterns = [
    path("api/", include("apps.tools.urls")),
]
