from decimal import Decimal
from django import forms
from .models import Movie, Showtime, Theater


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = [
            'title',
            'genre',
            'language',
            'duration_mins',
            'certification',
            'rating',
            'release_date',
            'director',
            'cast',
            'synopsis',
            'poster_url',
            'backdrop_url',
            'trailer_url',
            'is_now_showing',
            'is_featured',
        ]
        labels = {
            'duration_mins': 'Duration (Minutes)',
            'rating': 'Audience Rating (0–10)',
            'poster_url': 'Poster Image URL',
            'backdrop_url': 'Banner Backdrop URL (Optional)',
            'trailer_url': 'Trailer URL (Optional)',
            'is_now_showing': 'Currently Now Showing',
            'is_featured': 'Feature on Home Hero Banner',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Interstellar'}),
            'genre': forms.Select(attrs={'class': 'form-input'}),
            'language': forms.Select(attrs={'class': 'form-input'}),
            'duration_mins': forms.NumberInput(attrs={'class': 'form-input', 'min': 30, 'max': 360}),
            'certification': forms.Select(attrs={'class': 'form-input'}),
            'rating': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1', 'min': 0, 'max': 10}),
            'release_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'director': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Director name'}),
            'cast': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Lead Actor 1, Lead Actor 2'}),
            'synopsis': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Write a compelling synopsis...'}),
            'poster_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://...'}),
            'backdrop_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://...'}),
            'trailer_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://youtube.com/...'}),
            'is_now_showing': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }

    def clean_duration_mins(self):
        mins = self.cleaned_data.get('duration_mins')
        if mins is not None and (mins < 30 or mins > 360):
            raise forms.ValidationError('Movie duration must be between 30 and 360 minutes.')
        return mins

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is not None and (rating < Decimal('0.0') or rating > Decimal('10.0')):
            raise forms.ValidationError('Rating must be between 0.0 and 10.0.')
        return rating


class TheaterForm(forms.ModelForm):
    class Meta:
        model = Theater
        fields = [
            'name',
            'city',
            'location',
            'screen_name',
            'screen_type',
            'total_rows',
            'seats_per_row',
            'latitude',
            'longitude',
        ]
        labels = {
            'name': 'Theater / Cinema Name',
            'screen_name': 'Screen Label',
            'screen_type': 'Audio / Projection Format',
            'total_rows': 'Number of Rows (3–10)',
            'seats_per_row': 'Seats per Row (4–14)',
            'latitude': 'Latitude (Optional — auto-filled by city)',
            'longitude': 'Longitude (Optional — auto-filled by city)',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. PVR Forum Koramangala'}),
            'city': forms.Select(attrs={'class': 'form-input'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Koramangala 7th Block'}),
            'screen_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Screen 1'}),
            'screen_type': forms.Select(attrs={'class': 'form-input'}),
            'total_rows': forms.NumberInput(attrs={'class': 'form-input', 'min': 3, 'max': 10}),
            'seats_per_row': forms.NumberInput(attrs={'class': 'form-input', 'min': 4, 'max': 14}),
            'latitude': forms.NumberInput(attrs={'class': 'form-input', 'step': 'any', 'placeholder': 'e.g. 12.9352'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-input', 'step': 'any', 'placeholder': 'e.g. 77.6110'}),
        }


class ShowtimeForm(forms.ModelForm):
    class Meta:
        model = Showtime
        fields = ['movie', 'theater', 'show_date', 'show_time', 'ticket_price', 'is_active']
        labels = {
            'show_date': 'Show Date',
            'show_time': 'Show Time',
            'ticket_price': 'Ticket Price (INR)',
            'is_active': 'Open for Booking',
        }
        widgets = {
            'movie': forms.Select(attrs={'class': 'form-input'}),
            'theater': forms.Select(attrs={'class': 'form-input'}),
            'show_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'show_time': forms.TimeInput(attrs={'class': 'form-input', 'type': 'time'}),
            'ticket_price': forms.NumberInput(attrs={'class': 'form-input', 'step': '10.00', 'min': 50}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }

    def clean(self):
        cleaned = super().clean()
        theater = cleaned.get('theater')
        show_date = cleaned.get('show_date')
        show_time = cleaned.get('show_time')
        if theater and show_date and show_time:
            qs = Showtime.objects.filter(
                theater=theater, show_date=show_date, show_time=show_time
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    'A showtime is already scheduled for this theater screen at the exact same date and time.'
                )
        return cleaned
