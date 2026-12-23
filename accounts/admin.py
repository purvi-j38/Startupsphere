from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "industry_experience", "created_at")
    search_fields = ("user__username", "user__email", "industry_experience")
