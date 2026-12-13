"""Корневая конфигурация маршрутов проекта."""
from django.conf import settings
from django.contrib import admin
from django.conf.urls.static import static
from django.urls import include, path

from homepage.views import catch_all_404

urlpatterns = [
    path("users/", include("users.urls")),
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("parameters/", include("parameters.urls")),
    path("measurements/", include("measurements.urls")),
    path("items/", include("items.urls")),

]

handler404 = "homepage.views.page_not_found"

if "debug_toolbar" in settings.INSTALLED_APPS:
    from debug_toolbar.toolbar import debug_toolbar_urls
    urlpatterns = debug_toolbar_urls() + urlpatterns

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += [path("<path:unmatched_path>", catch_all_404)]
