"""Корневая конфигурация маршрутов проекта."""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from homepage.views import catch_all_404

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("parameters/", include("parameters.urls")),
    path("measurements/", include("measurements.urls")),
    path("items/", include("items.urls")),
    path("<path:unmatched_path>", catch_all_404),
]

handler404 = "homepage.views.page_not_found"

if "debug_toolbar" in settings.INSTALLED_APPS:
    from debug_toolbar.toolbar import debug_toolbar_urls
    urlpatterns = debug_toolbar_urls() + urlpatterns
