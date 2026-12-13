from django.urls import path

from . import views

app_name = "measurements"

urlpatterns = [
    path("", views.MeasurementListView.as_view(), name="list"),
    path("review/", views.review, name="review"),
    path(
        "<int:value_id>/cancel/confirm/",
        views.cancel_confirm,
        name="cancel_confirm",
    ),
    path("create/", views.MeasurementCreateView.as_view(), name="create"),
    path(
        "<int:value_id>/edit/",
        views.MeasurementUpdateView.as_view(),
        name="edit",
    ),
    path("<int:value_id>/cancel/", views.measurement_cancel, name="cancel"),
    path("by-date/", views.measurements_by_date, name="by_date"),
    path(
        "<int:value_id>/", views.MeasurementDetailView.as_view(), name="detail"
    ),
]
