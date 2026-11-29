from django.urls import path

from . import views

app_name = "items"

urlpatterns = [
    path("", views.items, name="list"),
    path("create/", views.item_create, name="create"),
    path("<int:item_id>/edit/", views.item_edit, name="edit"),
    path("<int:item_id>/", views.item_detail, name="detail"),
    path("<slug:slug>/", views.item_by_slug, name="by_slug"),
]
