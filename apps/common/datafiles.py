"""Читання JSON-довідників без бази даних.

Файли лежать у ``apps/<app>/data/`` і редагуються вручну. Будь-яка помилка
форми даних перетворюється на ``ImproperlyConfigured`` з людським текстом —
де саме і що не так.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from django.core.exceptions import ImproperlyConfigured


def read_json(path: Path, label: str) -> Any:
    if not path.exists():
        raise ImproperlyConfigured(f"{label}: файл не знайдено — {path}")

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ImproperlyConfigured(
            f"{label}: невалідний JSON у {path.name} "
            f"(рядок {error.lineno}, колонка {error.colno}): {error.msg}"
        ) from error


def read_json_list(path: Path, label: str) -> list[Any]:
    data = read_json(path, label)
    if not isinstance(data, list):
        raise ImproperlyConfigured(
            f"{label}: очікується JSON-масив, а не {type(data).__name__} ({path.name})"
        )
    if not data:
        raise ImproperlyConfigured(f"{label}: масив порожній ({path.name})")
    return data
