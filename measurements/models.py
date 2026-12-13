from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class MeasurementQuerySet(models.QuerySet):
    def active(self):
        return self.exclude(status=Measurement.Status.CANCELLED)

    def cancelled(self):
        return self.filter(status=Measurement.Status.CANCELLED)

    def completed(self):
        return self.filter(status=Measurement.Status.COMPLETED)

    def with_details(self):
        return self.select_related("user", "parameter")

    def for_date(self, selected_date):
        return self.filter(value_date=selected_date)


class Measurement(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Актуальна"
        CANCELLED = "CANCELLED", "Отменена"
        COMPLETED = "COMPLETED", "Подтверждена"

    status = models.CharField(
        "Статус",
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Отменённая мерка не участвует в подборе размера.",
    )
    objects = MeasurementQuerySet.as_manager()

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="measurements",
        verbose_name="Пользователь",
    )
    parameter = models.ForeignKey(
        "parameters.Parameter",
        on_delete=models.PROTECT,
        related_name="measurements",
        verbose_name="Параметр",
    )
    amount = models.FloatField("Значение", validators=[MinValueValidator(0.1)])
    value_date = models.DateField("Дата", default=timezone.localdate)

    class Meta:
        permissions = [
            ("review_measurement", "Просмотр всех мерок для проверки")
        ]
        ordering = ("id",)
        verbose_name = "мерка"
        verbose_name_plural = "Мерки"
        indexes = [models.Index(fields=["value_date"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0), name="positive_amount"
            ),
            models.UniqueConstraint(
                fields=["user", "parameter", "value_date"],
                condition=~models.Q(status="CANCELLED"),
                name="unique_daily_measurement",
            ),
        ]

    @property
    def in_range(self):
        return (
            self.parameter.min_value <= self.amount <= self.parameter.max_value
        )

    def clean(self):
        if self.value_date and self.value_date > timezone.localdate():
            raise ValidationError(
                {
                    "value_date": "Дата не может быть в будущем.",
                }
            )
        if self.parameter_id and self.amount is not None and not self.in_range:
            raise ValidationError(
                {
                    "amount": "Значение вне допустимого диапазона параметра.",
                }
            )

    def get_absolute_url(self):
        return reverse("measurements:detail", args=[self.pk])

    def __str__(self):
        return f"{self.user}: {self.parameter} — {self.amount}"
