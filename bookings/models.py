import secrets
import string
from django.contrib.auth.models import User
from django.db import models
from movies.models import Showtime


def generate_booking_code():
    chars = string.ascii_uppercase + string.digits
    return 'CV-' + ''.join(secrets.choice(chars) for _ in range(6))


class Booking(models.Model):
    STATUS_CONFIRMED = 'CONFIRMED'
    STATUS_CANCELLED = 'CANCELLED'
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    showtime = models.ForeignKey(Showtime, on_delete=models.CASCADE, related_name='bookings')
    booking_code = models.CharField(max_length=16, unique=True, blank=True)
    seat_numbers = models.CharField(
        max_length=120,
        help_text='Comma-separated seat labels, e.g. B4,B5',
    )
    num_tickets = models.PositiveSmallIntegerField(default=1)
    total_amount = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    customer_name = models.CharField(max_length=120)
    customer_email = models.EmailField()
    special_requests = models.CharField(
        max_length=255,
        blank=True,
        help_text='Optional notes (e.g. wheelchair access, popcorn combo)',
    )
    booked_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-booked_at']

    @property
    def seat_list(self):
        return [s.strip().upper() for s in self.seat_numbers.split(',') if s.strip()]

    def save(self, *args, **kwargs):
        if not self.booking_code:
            code = generate_booking_code()
            while Booking.objects.filter(booking_code=code).exists():
                code = generate_booking_code()
            self.booking_code = code

        seats = self.seat_list
        self.seat_numbers = ','.join(seats)
        self.num_tickets = len(seats)
        if self.showtime_id:
            self.total_amount = self.showtime.ticket_price * self.num_tickets
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.booking_code} — {self.showtime.movie.title} ({self.seat_numbers})'
