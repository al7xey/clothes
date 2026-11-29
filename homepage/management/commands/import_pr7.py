import sqlite3
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from homepage.models import User
from items.models import Item
from measurements.models import Measurement
from parameters.models import Parameter


class Command(BaseCommand):
    help = "Перенос данных ПР7 в ORM без изменения исходной базы"

    def add_arguments(self, parser):
        parser.add_argument("--source", type=Path,
                            default=settings.BASE_DIR / "data/clothes.sqlite")

    @transaction.atomic
    def handle(self, *args, **options):
        source = options["source"].resolve()
        if not source.is_file():
            raise CommandError("Исходная база не найдена.")
        if source == Path(settings.DATABASES["default"]["NAME"]).resolve():
            raise CommandError("Исходная и целевая базы должны различаться.")
        try:
            connection = sqlite3.connect(
                source.as_uri() + "?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
            with connection:
                tables = {name: [dict(row) for row in connection.execute(
                    f"SELECT * FROM {name}")] for name in (
                        "users", "parameters", "measurements", "items")}
            connection.close()
            mapping = [(User, "users"), (Parameter, "parameters"),
                       (Measurement, "measurements"), (Item, "items")]
            for model, table in mapping:
                for row in tables[table]:
                    pk = row.pop("id")
                    if table == "measurements":
                        row["value_date"] = date.fromisoformat(
                            row["value_date"])
                    current, created = model.objects.get_or_create(
                        pk=pk, defaults=row)
                    if not created and any(
                            getattr(current, key) != val
                            for key, val in row.items()):
                        raise CommandError(
                            f"Конфликт {table}, id={pk}. Перенос отменён.")
                    current.full_clean()
                self.stdout.write(f"{table}: проверено {len(tables[table])}")
        except (sqlite3.Error, ValueError, ValidationError) as error:
            raise CommandError(str(error)) from error
        self.stdout.write(self.style.SUCCESS("Перенос завершён."))
