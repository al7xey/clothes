from django.contrib import admin

from .models import Parameter


@admin.register(Parameter)
class ParameterAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "unit", "min_value", "max_value", "range_width",
    )
    list_display_links = ("id", "name")
    list_editable = ("unit",)
    search_fields = ("name",)
    list_filter = ("unit",)
    ordering = ("id",)
    readonly_fields = ("range_width",)
    list_per_page = 10
