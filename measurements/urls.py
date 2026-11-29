from django.urls import path

from . import views

app_name = "measurements"

urlpatterns = [
    path("", views.measurements, name="list"),
    path("create/", views.measurement_create, name="create"),
    path("<int:value_id>/edit/", views.measurement_edit, name="edit"),
    path("<int:value_id>/cancel/", views.measurement_cancel, name="cancel"),
    path("by-date/", views.measurements_by_date, name="by_date"),
    path("<int:value_id>/", views.measurement_detail, name="detail"),
]
