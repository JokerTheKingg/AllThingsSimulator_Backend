"""Закриті списки значень контракту.

Дзеркалять ``AllThingsSimulator_Frontend/src/data/types.ts``:
одна літера не та — і картка не потрапить у фільтр або втратить іконку.
Новий icon-ключ додається тут **і** у фронтовому ``components/Icon.tsx``.
"""

from django.db import models


class ToolCategory(models.TextChoices):
    DAILY = "Щоденні інструменти", "Щоденні інструменти"
    SIMULATORS = "Симулятори", "Симулятори"
    EXPERIMENTS = "Експерименти", "Експерименти"
    RANDOM = "Випадкове", "Випадкове"


class ToolAccent(models.TextChoices):
    RED = "red", "Red"
    BLUE = "blue", "Blue"
    YELLOW = "yellow", "Yellow"
    GREEN = "green", "Green"


class ToolIcon(models.TextChoices):
    RULER = "ruler", "Ruler"
    RADAR = "radar", "Radar"
    GAUGE = "gauge", "Gauge"
    THERMOMETER = "thermometer", "Thermometer"
    COMPASS = "compass", "Compass"
    RADIO = "radio", "Radio"
    COIN = "coin", "Coin"
    OSCILLOSCOPE = "oscilloscope", "Oscilloscope"
    CRT = "crt", "CRT"
    CELLULAR = "cellular", "Cellular"
    SAND = "sand", "Sand"


class ToolStatus(models.TextChoices):
    READY = "ready", "Ready"
    PLANNED = "planned", "Planned"
