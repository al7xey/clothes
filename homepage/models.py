from django.db import models


class User(models.Model):
    name = models.CharField("ФИО", max_length=150)
    email = models.EmailField("Почта", unique=True)

    class Meta:
        ordering = ("id",)
        verbose_name = "пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.name
