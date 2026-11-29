from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создать группу с доступом только к просмотру предметных данных"

    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Наблюдатели")
        permissions = Permission.objects.filter(
            content_type__app_label__in=[
                "homepage", "items", "parameters", "measurements"],
            codename__startswith="view_",
        )
        group.permissions.set(permissions)
        self.stdout.write("Группа Наблюдатели настроена.")
