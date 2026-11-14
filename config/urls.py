"""Кореневі маршрути API.

Контракт із фронтендом (AllThingsSimulator_Frontend/src/lib):

    GET /api/tools                  -> Tool[]          (голий масив)
    GET /api/tools/{slug}           -> Tool            (404, якщо немає)
    GET /api/radio/stations         -> RadioStation[]  (голий масив)
    GET /api/health                 -> {"ok": true}    (health check Render)

Слеш на кінці необов'язковий в обидва боки — фронт кличе шлях без нього.
Адмінки й бази даних у проєкті немає.
"""

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.common.views import api_root

urlpatterns = [
    path("", api_root, name="api-root"),
    path("api/", include("apps.common.urls")),
    path("api/", include("apps.tools.urls")),
    path("api/", include("apps.radio.urls")),
    # Документація: /api/schema/ (OpenAPI 3) і /api/docs/ (Swagger UI з CDN).
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
