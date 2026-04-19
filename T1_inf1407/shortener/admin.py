from django.contrib import admin
from .models import ShortenedURL

@admin.register(ShortenedURL)
class ShortenedURLAdmin(admin.ModelAdmin):
    list_display = ['short_code', 'original_url', 'owner', 'access_count', 'created_at']
    list_filter = ['owner']
    search_fields = ['short_code', 'original_url']
