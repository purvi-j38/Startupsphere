from django.contrib import admin
from .models import SavedReport


@admin.register(SavedReport)
class SavedReportAdmin(admin.ModelAdmin):
    list_display = ("user", "startup_analysis", "created_at")
    search_fields = ("user__username", "startup_analysis__startup_idea__name")
