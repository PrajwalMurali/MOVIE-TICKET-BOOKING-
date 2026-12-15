from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_code', 'user', 'showtime', 'seat_numbers', 'num_tickets', 'total_amount', 'status', 'booked_at')
    list_filter = ('status', 'showtime__show_date')
    search_fields = ('booking_code', 'user__username', 'customer_name', 'showtime__movie__title')
