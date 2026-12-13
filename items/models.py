from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from unidecode import unidecode

from models.items import Item as SizeHelper


class Item(models.Model):
    image = models.ImageField(
        "Фотография", upload_to="items/%Y/%m/", blank=True
    )
    slug = models.SlugField(
        "Адрес страницы", max_length=190, unique=True, blank=True, null=True
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="items",
        verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=150)
    size = models.CharField(
        "Размер",
        max_length=3,
        choices=[(s, s) for s in ("XS", "S", "M", "L", "XL", "XXL")],
    )

    class Meta:
        ordering = ("id",)
        verbose_name = "вещь"
        verbose_name_plural = "Вещи"

    def save(self, *args, **kwargs):
        # id делает адрес уникальным даже у вещей с одинаковым названием.
        if not self.slug:
            super().save(*args, **kwargs)
            self.slug = f"{slugify(unidecode(self.name)) or 'item'}-{self.pk}"
            super().save(update_fields=["slug"])
        else:
            super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("items:by_slug", args=[self.slug])

    def fit_status(self):
        # При одинаковой дате выбираем последнюю добавленную мерку.
        chest = (
            self.user.measurements.active()
            .filter(parameter_id=1)
            .order_by("-value_date", "-id")
            .first()
        )
        if chest is None:
            return None
        return SizeHelper.recommend_size(chest.amount) == self.size

    def __str__(self):
        return f"{self.name} ({self.size})"
