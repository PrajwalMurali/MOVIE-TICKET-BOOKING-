from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'preferred_city', 'phone', 'created_at')
    list_filter = ('role', 'preferred_city')
    search_fields = ('user__username', 'user__email', 'phone')
