"""Серіалізатори радіостанцій (View у MVC).

`streamUrl` — саме так, camelCase: фронтовий адаптер (`src/lib/radioApi.ts`)
приймає і snake_case, але контракт зафіксований camelCase.
"""

from rest_framework import serializers


class RadioStationSerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()
    country = serializers.CharField()
    genre = serializers.CharField()
    streamUrl = serializers.CharField(source="stream_url")
    favicon = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # favicon опційний: краще не віддавати ключ зовсім, ніж null.
        if not data.get("favicon"):
            data.pop("favicon", None)
        return data


class RadioListQuerySerializer(serializers.Serializer):
    search = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        help_text="Пошук за назвою, країною або жанром.",
    )
    genre = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=50,
        help_text="Точний жанр (без урахування регістру).",
    )
