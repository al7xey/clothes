import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    password = models.CharField("Пароль", max_length=128, default="!")
    name = models.CharField("ФИО", max_length=150)
    email = models.EmailField("Почта", unique=True)

    class Meta:
        ordering = ("id",)
        verbose_name = "пользователь"
        verbose_name_plural = "Пользователи"

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = "legacy-" + uuid.uuid4().hex[:16]
            self.set_unusable_password()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name or self.username
