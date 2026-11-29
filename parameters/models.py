from django.core.exceptions import ValidationError
from django.db import models


class Parameter(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)
    unit = models.CharField("Единица измерения", max_length=15, default="см")
    min_value = models.FloatField("Минимум")
    max_value = models.FloatField("Максимум")

    range_width = models.GeneratedField(
        expression=models.F("max_value") - models.F("min_value"),
        output_field=models.FloatField(), db_persist=True,
        verbose_name="Ширина диапазона",
    )

    class Meta:
        ordering = ("id",)
        verbose_name = "параметр"
        verbose_name_plural = "Параметры"
        constraints = [models.CheckConstraint(
            condition=models.Q(min_value__lt=models.F("max_value")),
            name="parameter_valid_range",
        )]

    def clean(self):
        if (self.min_value is not None and self.max_value is not None
                and self.min_value >= self.max_value):
            raise ValidationError("Минимум должен быть меньше максимума.")

    def __str__(self):
        return self.name
