from django import forms
from .models import Booking


def validate_seats_for_showtime(raw_seats, showtime, exclude_booking_id=None):
    seats = [s.strip().upper() for s in (raw_seats or '').split(',') if s.strip()]
    # Deduplicate preserving order
    seen = set()
    unique_seats = []
    for s in seats:
        if s not in seen:
            seen.add(s)
            unique_seats.append(s)

    if not unique_seats:
        raise forms.ValidationError('Please select at least one seat from the seat map.')
    if len(unique_seats) > 10:
        raise forms.ValidationError('You can book at most 10 seats in a single transaction.')

    valid_seats = set(showtime.theater.get_all_seat_codes())
    invalid = [s for s in unique_seats if s not in valid_seats]
    if invalid:
        raise forms.ValidationError(f'Invalid seat selection: {", ".join(invalid)}.')

    already_booked = showtime.get_booked_seats(exclude_booking_id=exclude_booking_id)
    conflicts = [s for s in unique_seats if s in already_booked]
    if conflicts:
        raise forms.ValidationError(
            f'Seat(s) {", ".join(conflicts)} are already booked. Please choose available seats.'
        )

    return ','.join(unique_seats)


class BookingCreateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['seat_numbers', 'customer_name', 'customer_email', 'special_requests']
        labels = {
            'seat_numbers': 'Selected Seats',
            'customer_name': 'Ticket Holder Name',
            'customer_email': 'E-Ticket Email',
            'special_requests': 'Snacks / Special Requests (Optional)',
        }
        widgets = {
            'seat_numbers': forms.TextInput(
                attrs={
                    'class': 'form-input',
                    'id': 'id_seat_numbers',
                    'placeholder': 'Click seats on the map (e.g. C4,C5)',
                    'readonly': 'readonly',
                }
            ),
            'customer_name': forms.TextInput(
                attrs={'class': 'form-input', 'placeholder': 'Full name for ticket'}
            ),
            'customer_email': forms.EmailInput(
                attrs={'class': 'form-input', 'placeholder': 'email@example.com'}
            ),
            'special_requests': forms.TextInput(
                attrs={'class': 'form-input', 'placeholder': 'e.g. Large caramel popcorn, aisle assistance'}
            ),
        }

    def __init__(self, *args, showtime=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.showtime = showtime

    def clean_seat_numbers(self):
        raw = self.cleaned_data.get('seat_numbers', '')
        if not self.showtime:
            raise forms.ValidationError('Showtime context is missing.')
        return validate_seats_for_showtime(raw, self.showtime)


class BookingUpdateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['seat_numbers', 'customer_name', 'customer_email', 'special_requests', 'status']
        labels = {
            'seat_numbers': 'Selected Seats',
            'customer_name': 'Ticket Holder Name',
            'customer_email': 'E-Ticket Email',
            'special_requests': 'Snacks / Special Requests',
            'status': 'Booking Status',
        }
        widgets = {
            'seat_numbers': forms.TextInput(
                attrs={'class': 'form-input', 'id': 'id_seat_numbers'}
            ),
            'customer_name': forms.TextInput(attrs={'class': 'form-input'}),
            'customer_email': forms.EmailInput(attrs={'class': 'form-input'}),
            'special_requests': forms.TextInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, is_admin=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.is_admin = is_admin
        if not is_admin:
            self.fields.pop('status', None)

    def clean_seat_numbers(self):
        raw = self.cleaned_data.get('seat_numbers', '')
        return validate_seats_for_showtime(
            raw, self.instance.showtime, exclude_booking_id=self.instance.pk
        )
