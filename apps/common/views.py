"""Спільні в'юхи: health check і корінь API."""

from django.http import JsonResponse
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

HealthResponseSerializer = inline_serializer(
    name="HealthResponse",
    fields={"ok": serializers.BooleanField()},
)


def api_root(request):
    """Людяна точка входу: що це за API і де документація."""
    return JsonResponse(
        {
            "name": "AllThingsSimulator API",
            "version": "1.1.0",
            "endpoints": {
                "tools": request.build_absolute_uri("/api/tools"),
                "radio": request.build_absolute_uri("/api/radio/stations"),
                "health": request.build_absolute_uri("/api/health"),
                "docs": request.build_absolute_uri("/api/docs/"),
                "schema": request.build_absolute_uri("/api/schema/"),
            },
        },
        json_dumps_params={"ensure_ascii": False},
    )


class HealthView(APIView):
    """GET /api/health -> {"ok": true}. Використовується Render health check."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(summary="Health check", responses=HealthResponseSerializer)
    def get(self, request):
        return Response({"ok": True})
