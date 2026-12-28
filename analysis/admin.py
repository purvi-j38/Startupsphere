from django.contrib import admin
from .models import StartupAnalysis, GeminiAnalysisCache


@admin.register(StartupAnalysis)
class StartupAnalysisAdmin(admin.ModelAdmin):
    list_display = ("startup_idea", "score", "verdict", "cache_key_short", "created_at")
    list_filter = ("verdict", "created_at")
    search_fields = ("startup_idea__name", "cache_key")

    @admin.display(description="Cache Key")
    def cache_key_short(self, obj):
        return obj.cache_key[:12] if obj.cache_key else "-"


@admin.register(GeminiAnalysisCache)
class GeminiAnalysisCacheAdmin(admin.ModelAdmin):
    list_display = ("cache_key_short", "model_name", "prompt_version", "hit_count", "created_at")
    list_filter = ("model_name", "prompt_version", "created_at")
    search_fields = ("cache_key",)

    @admin.display(description="Cache Key")
    def cache_key_short(self, obj):
        return obj.cache_key[:12]
