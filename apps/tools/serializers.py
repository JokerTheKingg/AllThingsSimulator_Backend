"""Серіалізатори каталогу: форма JSON і валідація query-параметрів.

Це «View» у MVC: жодної бізнес-логіки, лише перетворення доменного об'єкта
на контракт і назад. Набір полів закритий — див. ``src/data/types.ts``.
"""

from rest_framework import serializers

from .enums import ToolAccent, ToolCategory, ToolIcon, ToolStatus


class ToolSerializer(serializers.Serializer):
    """Рівно вісім полів контракту, без внутрішнього ``sort_order``."""

    slug = serializers.CharField()
    name = serializers.CharField()
    category = serializers.ChoiceField(choices=ToolCategory.choices)
    description = serializers.CharField()
    meta = serializers.CharField()
    accent = serializers.ChoiceField(choices=ToolAccent.choices)
    icon = serializers.ChoiceField(choices=ToolIcon.choices)
    status = serializers.ChoiceField(choices=ToolStatus.choices)


class ToolListQuerySerializer(serializers.Serializer):
    """Необов'язкові фільтри для GET /api/tools.

    Без параметрів поведінка незмінна — голий масив усіх інструментів.
    """

    category = serializers.ChoiceField(
        choices=ToolCategory.choices,
        required=False,
        error_messages={"invalid_choice": "Невідома категорія."},
    )
    status = serializers.ChoiceField(
        choices=ToolStatus.choices,
        required=False,
        error_messages={"invalid_choice": "Невідомий статус."},
    )
    q = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        help_text="Пошук за назвою, описом або slug.",
    )
