from django.db import models
from django.urls import reverse

from models.items import Item as SizeHelper


class Item(models.Model):
    user = models.ForeignKey(
        "homepage.User", on_delete=models.PROTECT,
        related_name="items", verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=150)
    size = models.CharField(
        "Размер", max_length=3,
        choices=[(s, s) for s in ("XS", "S", "M", "L", "XL", "XXL")],
    )

    class Meta:
        ordering = ("id",)
        verbose_name = "вещь"
        verbose_name_plural = "Вещи"

    def get_absolute_url(self):
        return reverse("items:detail", args=[self.pk])

    def fit_status(self):
        # При одинаковой дате выбираем последнюю добавленную мерку.
        chest = self.user.measurements.filter(parameter_id=1).order_by(
            "-value_date", "-id").first()
        if chest is None:
            return None
        return SizeHelper.recommend_size(chest.amount) == self.size

    def __str__(self):
        return f"{self.name} ({self.size})"
