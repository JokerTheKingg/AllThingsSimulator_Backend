"""Спільні очікування контракту для тестів каталогу."""

# Поля, які фронт читає в src/data/types.ts. Рівно ці й нічого більше.
CONTRACT_FIELDS = {
    "slug",
    "name",
    "category",
    "description",
    "meta",
    "accent",
    "icon",
    "status",
}

EXPECTED_SLUGS = [
    "geiger",
    "ruler",
    "barometer",
    "thermo",
    "compass",
    "radio",
    "coin",
    "oscilloscope",
]

CATEGORIES = {"Щоденні інструменти", "Симулятори", "Експерименти", "Випадкове"}
ACCENTS = {"red", "blue", "yellow", "green"}
ICONS = {
    "ruler",
    "radar",
    "gauge",
    "thermometer",
    "compass",
    "radio",
    "coin",
    "oscilloscope",
    "crt",
    "cellular",
    "sand",
}
STATUSES = {"ready", "planned"}
