"""Налаштування проєкту, розділені за оточеннями.

- ``config.settings.dev``  — локальна розробка (DEBUG=True, SQLite).
- ``config.settings.prod`` — продакшн (Render, DEBUG=False, обов'язковий секрет).

Спільне для обох — у ``config.settings.base``.
"""
