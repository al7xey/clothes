from django.contrib import admin

from measurements.admin import MeasurementInline
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email")
    search_fields = ("name", "email")
    ordering = ("name",)
    list_per_page = 10
    inlines = (MeasurementInline,)
    readonly_fields = ("id",)


admin.site.site_header = "Учёт размеров одежды"
admin.site.site_title = "Одежда — администрирование"
admin.site.index_title = "Управление данными"
