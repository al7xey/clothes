from django.db import migrations
from django.utils.text import slugify
from unidecode import unidecode


def fill_slugs(apps, schema_editor):
    Item = apps.get_model("items", "Item")
    for item in Item.objects.filter(slug__isnull=True):
        name = slugify(unidecode(item.name)) or "item"
        item.slug = f"{name}-{item.pk}"
        item.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("items", "0002_item_slug")]
    operations = [migrations.RunPython(fill_slugs, migrations.RunPython.noop)]
