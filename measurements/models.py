from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Measurement(models.Model):
    user = models.ForeignKey(
        "homepage.User", on_delete=models.PROTECT,
        related_name="measurements", verbose_name="Пользователь",
    )
    parameter = models.ForeignKey(
        "parameters.Parameter", on_delete=models.PROTECT,
        related_name="measurements", verbose_name="Параметр",
    )
    amount = models.FloatField("Значение", validators=[MinValueValidator(0.1)])
    value_date = models.DateField("Дата", default=timezone.localdate)

    class Meta:
        ordering = ("id",)
        verbose_name = "мерка"
        verbose_name_plural = "Мерки"
        indexes = [models.Index(fields=["value_date"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0), name="positive_amount"),
            models.UniqueConstraint(
                fields=["user", "parameter", "value_date"],
                name="unique_daily_measurement"),
        ]

    @property
    def in_range(self):
        return (self.parameter.min_value <= self.amount
                <= self.parameter.max_value)

    def clean(self):
        if self.value_date and self.value_date > timezone.localdate():
            raise ValidationError({
                "value_date": "Дата не может быть в будущем.",
            })
        if self.parameter_id and self.amount is not None and not self.in_range:
            raise ValidationError({
                "amount": "Значение вне допустимого диапазона параметра.",
            })

    def get_absolute_url(self):
        return reverse("measurements:detail", args=[self.pk])

    def __str__(self):
        return f"{self.user}: {self.parameter} — {self.amount}"
