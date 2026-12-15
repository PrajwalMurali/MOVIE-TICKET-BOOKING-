from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class Movie(models.Model):
    GENRE_CHOICES = [
        ('Action', 'Action'),
        ('Sci-Fi', 'Sci-Fi'),
        ('Drama', 'Drama'),
        ('Thriller', 'Thriller'),
        ('Comedy', 'Comedy'),
        ('Adventure', 'Adventure'),
        ('Animation', 'Animation'),
        ('Horror', 'Horror'),
        ('Romance', 'Romance'),
    ]

    LANGUAGE_CHOICES = [
        ('English', 'English'),
        ('Hindi', 'Hindi'),
        ('Kannada', 'Kannada'),
        ('Tamil', 'Tamil'),
        ('Telugu', 'Telugu'),
        ('Malayalam', 'Malayalam'),
    ]

    CERTIFICATION_CHOICES = [
        ('U', 'U (Universal)'),
        ('UA', 'U/A (Parental Guidance)'),
        ('A', 'A (Adults Only)'),
    ]

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    genre = models.CharField(max_length=40, choices=GENRE_CHOICES)
    language = models.CharField(max_length=40, choices=LANGUAGE_CHOICES, default='English')
    duration_mins = models.PositiveIntegerField(
        validators=[MinValueValidator(30), MaxValueValidator(360)],
        help_text='Runtime in minutes (e.g. 148)',
    )
    certification = models.CharField(max_length=5, choices=CERTIFICATION_CHOICES, default='UA')
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=Decimal('8.0'),
        validators=[MinValueValidator(Decimal('0.0')), MaxValueValidator(Decimal('10.0'))],
        help_text='Audience score out of 10',
    )
    release_date = models.DateField()
    director = models.CharField(max_length=120)
    cast = models.CharField(max_length=255, help_text='Comma-separated lead actors')
    synopsis = models.TextField()
    poster_url = models.URLField(blank=True, help_text='Direct image URL for the movie poster')
    backdrop_url = models.URLField(blank=True, help_text='Optional wide banner image URL')
    trailer_url = models.URLField(blank=True, help_text='Optional YouTube or trailer URL')
    is_now_showing = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', '-rating', '-release_date']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'movie'
            slug = base_slug
            counter = 1
            while Movie.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def formatted_duration(self):
        hours = self.duration_mins // 60
        mins = self.duration_mins % 60
        return f'{hours}h {mins}m' if hours else f'{mins}m'

    def __str__(self):
        return f'{self.title} ({self.language})'


class Theater(models.Model):
    SCREEN_TYPES = [
        ('IMAX', 'IMAX Laser'),
        ('Dolby Atmos', 'Dolby Atmos'),
        ('4DX', '4DX Experience'),
        ('Standard', 'Standard 2D'),
    ]

    CITY_CHOICES = [
        ('Bengaluru', 'Bengaluru'),
        ('Mumbai', 'Mumbai'),
        ('New Delhi', 'New Delhi'),
        ('Hyderabad', 'Hyderabad'),
        ('Chennai', 'Chennai'),
    ]

    name = models.CharField(max_length=140, help_text='e.g. PVR Orion Mall')
    city = models.CharField(max_length=50, choices=CITY_CHOICES, default='Bengaluru')
    location = models.CharField(max_length=200, help_text='Neighborhood or mall address')
    screen_name = models.CharField(max_length=60, default='Screen 1')
    screen_type = models.CharField(max_length=30, choices=SCREEN_TYPES, default='Dolby Atmos')
    total_rows = models.PositiveSmallIntegerField(
        default=6,
        validators=[MinValueValidator(3), MaxValueValidator(10)],
    )
    seats_per_row = models.PositiveSmallIntegerField(
        default=10,
        validators=[MinValueValidator(4), MaxValueValidator(14)],
    )
    latitude = models.FloatField(
        null=True,
        blank=True,
        help_text='Optional latitude (auto-filled by city if left blank)',
    )
    longitude = models.FloatField(
        null=True,
        blank=True,
        help_text='Optional longitude (auto-filled by city if left blank)',
    )

    CITY_COORDS = {
        'Bengaluru': (12.9716, 77.5946),
        'Mumbai': (19.0760, 72.8777),
        'New Delhi': (28.6139, 77.2090),
        'Hyderabad': (17.3850, 78.4867),
        'Chennai': (13.0827, 80.2707),
    }

    class Meta:
        ordering = ['city', 'name', 'screen_name']
        unique_together = ('name', 'city', 'screen_name')

    def save(self, *args, **kwargs):
        if self.latitude is None or self.longitude is None:
            default_lat, default_lng = self.CITY_COORDS.get(self.city, (12.9716, 77.5946))
            if self.latitude is None:
                self.latitude = default_lat
            if self.longitude is None:
                self.longitude = default_lng
        super().save(*args, **kwargs)

    @property
    def google_maps_url(self):
        return f'https://www.google.com/maps/dir/?api=1&destination={self.latitude},{self.longitude}'

    @property
    def capacity(self):
        return self.total_rows * self.seats_per_row

    def get_row_labels(self):
        return [chr(65 + i) for i in range(self.total_rows)]

    def get_all_seat_codes(self):
        seats = []
        for row in self.get_row_labels():
            for col in range(1, self.seats_per_row + 1):
                seats.append(f'{row}{col}')
        return seats

    def __str__(self):
        return f'{self.name} — {self.screen_name} ({self.city})'


class Showtime(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='showtimes')
    theater = models.ForeignKey(Theater, on_delete=models.CASCADE, related_name='showtimes')
    show_date = models.DateField()
    show_time = models.TimeField()
    ticket_price = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('50.00')), MaxValueValidator(Decimal('5000.00'))],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['show_date', 'show_time']
        unique_together = ('theater', 'show_date', 'show_time')

    @property
    def total_seats(self):
        return self.theater.capacity

    def get_booked_seats(self, exclude_booking_id=None):
        qs = self.bookings.filter(status='CONFIRMED')
        if exclude_booking_id:
            qs = qs.exclude(pk=exclude_booking_id)
        booked = set()
        for b in qs:
            for seat in b.seat_list:
                booked.add(seat)
        return booked

    @property
    def available_seats_count(self):
        return max(0, self.total_seats - len(self.get_booked_seats()))

    @property
    def occupancy_percent(self):
        if self.total_seats == 0:
            return 0
        booked = len(self.get_booked_seats())
        return int((booked / self.total_seats) * 100)

    def __str__(self):
        return f'{self.movie.title} @ {self.theater.name} ({self.show_date} {self.show_time.strftime("%I:%M %p")})'
