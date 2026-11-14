from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import ToolListQuerySerializer, ToolSerializer
from .services import tool_catalog


class ToolListView(APIView):
    """GET /api/tools -> голий масив Tool[].

    Ніяких {"data": ...} чи {"tools": ...}: фронт робить Array.isArray(data)
    і на обгортці мовчки відкотиться на локальний каталог.
    """

    @extend_schema(
        summary="Каталог інструментів",
        description="Повертає голий масив інструментів у порядку sort_order.",
        parameters=[ToolListQuerySerializer],
        responses=ToolSerializer(many=True),
    )
    def get(self, request):
        query = ToolListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        filters = query.validated_data
        tools = tool_catalog.list_tools(
            category=filters.get("category"),
            status=filters.get("status"),
            query=filters.get("q"),
        )
        return Response(ToolSerializer(tools, many=True).data)


class ToolDetailView(APIView):
    """GET /api/tools/{slug} -> один Tool або 404."""

    @extend_schema(
        summary="Один інструмент",
        responses={
            200: ToolSerializer,
            404: OpenApiResponse(description="Інструмент не знайдено."),
        },
    )
    def get(self, request, slug: str):
        tool = tool_catalog.get_tool(slug)
        return Response(ToolSerializer(tool).data)
