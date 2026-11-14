from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RadioListQuerySerializer, RadioStationSerializer
from .services import radio_catalog


class RadioStationListView(APIView):
    """GET /api/radio/stations -> голий масив RadioStation[].

    Аудіо фронт тягне напряму зі `streamUrl`; бекенд лише віддає довідник.
    `search` і `genre` — необов'язкові, без них повертається весь каталог.
    """

    @extend_schema(
        summary="Каталог радіостанцій",
        description="Повертає голий масив станцій. Аудіопотоки не проксюються.",
        parameters=[RadioListQuerySerializer],
        responses=RadioStationSerializer(many=True),
    )
    def get(self, request):
        query = RadioListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        stations = radio_catalog.list_stations(
            search=query.validated_data.get("search"),
            genre=query.validated_data.get("genre"),
        )
        return Response(RadioStationSerializer(stations, many=True).data)
