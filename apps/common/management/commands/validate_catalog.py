"""Перевірка JSON-довідників без запуску сервера.

    python manage.py validate_catalog
    python manage.py validate_catalog --verbose

Команда читає ті самі файли, що й API, і падає з людським текстом, якщо
у довіднику одруківка в енумі, дубль slug/id, побитий URL або битий JSON.
Корисно як крок деплою та як швидка перевірка після ручного редагування.
"""

from django.core.exceptions import ImproperlyConfigured
from django.core.management.base import BaseCommand, CommandError

from apps.radio.repositories import load_radio_stations
from apps.tools.repositories import load_tools


class Command(BaseCommand):
    help = "Валідує JSON-довідники інструментів і радіостанцій."

    def add_arguments(self, parser):
        parser.add_argument(
            "--verbose",
            action="store_true",
            help="Показати кожен запис, а не лише підсумок.",
        )

    def handle(self, *args, **options):
        verbose = options["verbose"]

        try:
            tools = load_tools()
            stations = load_radio_stations()
        except ImproperlyConfigured as error:
            raise CommandError(str(error)) from error

        if verbose:
            self.stdout.write("Інструменти:")
            for tool in tools:
                self.stdout.write(
                    f"  {tool.sort_order:>3}  {tool.slug:<13} {tool.category:<20} {tool.status}"
                )

            self.stdout.write("Радіостанції:")
            for station in stations:
                self.stdout.write(
                    f"  {station.id:<16} {station.name:<28} {station.country:<16} {station.genre}"
                )

        categories = sorted({tool.category.value for tool in tools})
        genres = sorted({station.genre for station in stations})
        ready = sum(1 for tool in tools if tool.status.value == "ready")

        self.stdout.write(
            self.style.SUCCESS(
                f"OK: {len(tools)} інструментів ({ready} ready), "
                f"{len(stations)} радіостанцій, "
                f"{len(categories)} категорій, {len(genres)} жанрів."
            )
        )
