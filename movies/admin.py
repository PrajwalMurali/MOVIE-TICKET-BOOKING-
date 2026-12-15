from django.contrib import admin
from .models import Movie, Showtime, Theater


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'language', 'certification', 'rating', 'is_now_showing', 'is_featured')
    list_filter = ('genre', 'language', 'certification', 'is_now_showing', 'is_featured')
    search_fields = ('title', 'director', 'cast')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Theater)
class TheaterAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'screen_name', 'screen_type', 'total_rows', 'seats_per_row')
    list_filter = ('city', 'screen_type')
    search_fields = ('name', 'location')


@admin.register(Showtime)
class ShowtimeAdmin(admin.ModelAdmin):
    list_display = ('movie', 'theater', 'show_date', 'show_time', 'ticket_price', 'is_active')
    list_filter = ('show_date', 'is_active', 'theater__city')
    search_fields = ('movie__title', 'theater__name')
