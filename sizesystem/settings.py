"""Настройки Django-проекта sizesystem.

Справка по настройкам:
https://docs.djangoproject.com/en/5.2/topics/settings/
Полный список настроек:
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

import os
from pathlib import Path

# Пути внутри проекта задаются относительно BASE_DIR.
BASE_DIR = Path(__file__).resolve().parent.parent


# Базовые настройки для разработки. Для рабочей среды настройте их отдельно.
# В рабочей среде храните секретный ключ в безопасном месте.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "local-clothes-development-key")

# Не включайте режим отладки в рабочей среде.
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


# Подключенные приложения проекта.

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "homepage",
    "parameters",
    "measurements",
    "items",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "homepage.middleware.Custom404Middleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "sizesystem.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "homepage.context_processors.project_info",
                "users.context_processors.access_info",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "sizesystem.wsgi.application"


# Настройки базы данных.
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("DJANGO_DB_PATH", BASE_DIR / "db.sqlite3"),
    }
}


# Проверки надежности пароля.
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Язык и часовой пояс.
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "ru-RU"

TIME_ZONE = "Europe/Moscow"

USE_I18N = True

USE_TZ = True


# Статические файлы: CSS, JavaScript и изображения.
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# Тип первичного ключа по умолчанию.
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Панель запросов включается только явно и только в режиме разработки.
if DEBUG and os.environ.get("DJANGO_DEBUG_TOOLBAR") == "1":
    INSTALLED_APPS += ["debug_toolbar"]
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = ["127.0.0.1"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

AUTH_USER_MODEL = "homepage.User"
LOGIN_URL = "users:login"
LOGIN_REDIRECT_URL = "measurements:list"
LOGOUT_REDIRECT_URL = "homepage:index"
EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
EMAIL_FILE_PATH = BASE_DIR / "sent_emails"
DEFAULT_FROM_EMAIL = "clothes@localhost"
