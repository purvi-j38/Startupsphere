from django.contrib import admin
from .models import StartupIdea


@admin.register(StartupIdea)
class StartupIdeaAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "industry", "venture_type", "target_country", "created_at")
    list_filter = ("venture_type", "industry", "created_at")
    search_fields = ("name", "user__username", "industry", "target_country")
