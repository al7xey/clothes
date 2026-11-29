from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "size", "slug")
    list_display_links = ("id", "name")
    list_editable = ("size",)
    list_filter = ("size",)
    search_fields = ("name", "user__name")
    ordering = ("name",)
    list_per_page = 10
    list_select_related = ("user",)
    readonly_fields = ("slug",)
    view_on_site = True
