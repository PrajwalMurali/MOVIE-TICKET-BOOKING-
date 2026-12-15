from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import admin_required, is_user_admin
from movies.models import Showtime
from .forms import BookingCreateForm, BookingUpdateForm
from .models import Booking


def _build_seat_grid(showtime, booked_seats, preselected_seats=None):
    preselected = set(preselected_seats or [])
    rows = []
    for row_label in showtime.theater.get_row_labels():
        seats = []
        for col in range(1, showtime.theater.seats_per_row + 1):
            code = f'{row_label}{col}'
            seats.append(
                {
                    'code': code,
                    'col': col,
                    'is_booked': code in booked_seats,
                    'is_selected': code in preselected,
                }
            )
        rows.append({'label': row_label, 'seats': seats})
    return rows


def _check_booking_access(request, booking):
    if booking.user_id == request.user.id or is_user_admin(request.user):
        return None
    return render(
        request,
        '403.html',
        {
            'reason': 'You can only view or modify your own ticket bookings.',
            'requested_path': request.path,
        },
        status=403,
    )


@login_required
def select_seats_view(request, showtime_id):
    showtime = get_object_or_404(
        Showtime.objects.select_related('movie', 'theater'), pk=showtime_id, is_active=True
    )
    booked_seats = showtime.get_booked_seats()

    if request.method == 'POST':
        form = BookingCreateForm(request.POST, showtime=showtime)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.showtime = showtime
            booking.status = Booking.STATUS_CONFIRMED
            booking.save()
            messages.success(
                request,
                f'Booking {booking.booking_code} confirmed for seats {booking.seat_numbers}!',
            )
            return redirect('bookings:booking_detail', pk=booking.pk)
        messages.error(request, 'Could not complete booking. Please review the form errors.')
        preselected = [s.strip().upper() for s in request.POST.get('seat_numbers', '').split(',') if s.strip()]
    else:
        full_name = request.user.get_full_name().strip() or request.user.username
        form = BookingCreateForm(
            showtime=showtime,
            initial={'customer_name': full_name, 'customer_email': request.user.email},
        )
        preselected = []

    seat_rows = _build_seat_grid(showtime, booked_seats, preselected_seats=preselected)

    return render(
        request,
        'bookings/select_seats.html',
        {
            'showtime': showtime,
            'form': form,
            'seat_rows': seat_rows,
            'booked_count': len(booked_seats),
            'available_count': showtime.available_seats_count,
        },
    )


@login_required
def my_bookings_view(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    bookings = Booking.objects.select_related('showtime__movie', 'showtime__theater').filter(
        user=request.user
    )
    if q:
        bookings = bookings.filter(
            Q(booking_code__icontains=q)
            | Q(showtime__movie__title__icontains=q)
            | Q(showtime__theater__name__icontains=q)
            | Q(seat_numbers__icontains=q)
        )
    if status:
        bookings = bookings.filter(status=status)

    return render(
        request,
        'bookings/my_bookings.html',
        {
            'bookings': bookings,
            'q': q,
            'selected_status': status,
            'status_choices': Booking.STATUS_CHOICES,
        },
    )


@login_required
def booking_detail_view(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related('user', 'showtime__movie', 'showtime__theater'), pk=pk
    )
    denied = _check_booking_access(request, booking)
    if denied:
        return denied

    return render(request, 'bookings/booking_detail.html', {'booking': booking})


@login_required
def booking_update_view(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related('showtime__movie', 'showtime__theater'), pk=pk
    )
    denied = _check_booking_access(request, booking)
    if denied:
        return denied

    is_admin = is_user_admin(request.user)
    booked_seats = booking.showtime.get_booked_seats(exclude_booking_id=booking.pk)

    if request.method == 'POST':
        form = BookingUpdateForm(request.POST, instance=booking, is_admin=is_admin)
        if form.is_valid():
            updated = form.save()
            messages.success(request, f'Booking {updated.booking_code} updated successfully.')
            return redirect('bookings:booking_detail', pk=updated.pk)
        messages.error(request, 'Please correct the errors below.')
        preselected = [s.strip().upper() for s in request.POST.get('seat_numbers', '').split(',') if s.strip()]
    else:
        form = BookingUpdateForm(instance=booking, is_admin=is_admin)
        preselected = booking.seat_list

    seat_rows = _build_seat_grid(booking.showtime, booked_seats, preselected_seats=preselected)
    return render(
        request,
        'bookings/booking_edit.html',
        {
            'booking': booking,
            'showtime': booking.showtime,
            'form': form,
            'seat_rows': seat_rows,
        },
    )


@login_required
def booking_cancel_view(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    denied = _check_booking_access(request, booking)
    if denied:
        return denied

    if request.method == 'POST':
        booking.status = Booking.STATUS_CANCELLED
        booking.save(update_fields=['status', 'updated_at'])
        messages.info(request, f'Booking {booking.booking_code} has been cancelled and seats released.')
    return redirect('bookings:booking_detail', pk=booking.pk)


@login_required
def booking_delete_view(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    denied = _check_booking_access(request, booking)
    if denied:
        return denied

    if request.method == 'POST':
        code = booking.booking_code
        booking.delete()
        messages.success(request, f'Booking {code} has been permanently deleted.')
        if is_user_admin(request.user):
            return redirect('bookings:admin_booking_list')
        return redirect('bookings:my_bookings')

    return render(
        request,
        'movies/confirm_delete.html',
        {
            'object': booking,
            'object_type': 'Booking',
            'cancel_url': 'bookings:my_bookings',
        },
    )


@admin_required
def admin_booking_list_view(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    bookings = Booking.objects.select_related('user', 'showtime__movie', 'showtime__theater').all()

    if q:
        bookings = bookings.filter(
            Q(booking_code__icontains=q)
            | Q(user__username__icontains=q)
            | Q(customer_name__icontains=q)
            | Q(showtime__movie__title__icontains=q)
        )
    if status:
        bookings = bookings.filter(status=status)

    return render(
        request,
        'bookings/admin_booking_list.html',
        {
            'bookings': bookings,
            'q': q,
            'selected_status': status,
            'status_choices': Booking.STATUS_CHOICES,
        },
    )
