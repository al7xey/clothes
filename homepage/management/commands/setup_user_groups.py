from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создать группу проверяющих мерки"

    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Проверяющие мерки")
        permission = Permission.objects.get(
            content_type__app_label="measurements",
            codename="review_measurement")
        group.permissions.set([permission])
        self.stdout.write("Группа проверяющих настроена.")
