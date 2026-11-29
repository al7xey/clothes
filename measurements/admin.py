from django.contrib import admin

from .models import Measurement


@admin.action(description="Отменить выбранные мерки")
def cancel_measurements(modeladmin, request, queryset):
    queryset.update(status=Measurement.Status.CANCELLED)


class MeasurementInline(admin.TabularInline):
    model = Measurement
    extra = 0
    fields = ("parameter", "amount", "value_date", "status")
    show_change_link = True


@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "parameter", "amount", "value_date", "status",
    )
    list_display_links = ("id", "user")
    list_filter = ("status", "parameter", "value_date")
    search_fields = ("user__name", "parameter__name")
    ordering = ("-value_date", "id")
    list_per_page = 10
    list_select_related = ("user", "parameter")
    date_hierarchy = "value_date"
    readonly_fields = ("id",)
    actions = (cancel_measurements,)
