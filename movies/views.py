import json
import math
from collections import defaultdict
from django.contrib import messages
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import admin_required
from bookings.models import Booking
from .forms import MovieForm, ShowtimeForm, TheaterForm
from .models import Movie, Showtime, Theater


def _haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def home_view(request):
    featured_movie = (
        Movie.objects.filter(is_featured=True, is_now_showing=True).first()
        or Movie.objects.filter(is_now_showing=True).first()
        or Movie.objects.first()
    )
    now_showing = Movie.objects.filter(is_now_showing=True)[:8]
    coming_soon = Movie.objects.filter(is_now_showing=False)[:4]
    upcoming_showtimes = (
        Showtime.objects.select_related('movie', 'theater')
        .filter(is_active=True)
        .order_by('show_date', 'show_time')[:8]
    )

    stats = {
        'movies_count': Movie.objects.filter(is_now_showing=True).count(),
        'theaters_count': Theater.objects.count(),
        'showtimes_count': Showtime.objects.filter(is_active=True).count(),
        'bookings_count': Booking.objects.filter(status=Booking.STATUS_CONFIRMED).count(),
    }

    user_recent_bookings = []
    if request.user.is_authenticated:
        user_recent_bookings = (
            Booking.objects.select_related('showtime__movie', 'showtime__theater')
            .filter(user=request.user)[:3]
        )

    context = {
        'featured_movie': featured_movie,
        'now_showing': now_showing,
        'coming_soon': coming_soon,
        'upcoming_showtimes': upcoming_showtimes,
        'stats': stats,
        'user_recent_bookings': user_recent_bookings,
        'genres': [g[0] for g in Movie.GENRE_CHOICES],
        'languages': [l[0] for l in Movie.LANGUAGE_CHOICES],
        'cities': [c[0] for c in Theater.CITY_CHOICES],
    }
    return render(request, 'movies/home.html', context)


def movie_list_view(request):
    movies = Movie.objects.all()

    q = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '').strip()
    language = request.GET.get('language', '').strip()
    certification = request.GET.get('certification', '').strip()
    city = request.GET.get('city', '').strip()
    theater_id = request.GET.get('theater', '').strip()
    status = request.GET.get('status', '').strip()
    sort = request.GET.get('sort', 'featured').strip()

    if q:
        movies = movies.filter(
            Q(title__icontains=q)
            | Q(director__icontains=q)
            | Q(cast__icontains=q)
            | Q(synopsis__icontains=q)
        )
    if genre:
        movies = movies.filter(genre=genre)
    if language:
        movies = movies.filter(language=language)
    if certification:
        movies = movies.filter(certification=certification)
    if city:
        movies = movies.filter(showtimes__theater__city=city, showtimes__is_active=True).distinct()
    if theater_id:
        movies = movies.filter(showtimes__theater_id=theater_id, showtimes__is_active=True).distinct()
    if status == 'now_showing':
        movies = movies.filter(is_now_showing=True)
    elif status == 'coming_soon':
        movies = movies.filter(is_now_showing=False)

    sort_map = {
        'featured': ('-is_featured', '-rating'),
        'rating': ('-rating', 'title'),
        'newest': ('-release_date', 'title'),
        'title': ('title',),
    }
    movies = movies.order_by(*sort_map.get(sort, ('-is_featured', '-rating')))

    context = {
        'movies': movies,
        'q': q,
        'selected_genre': genre,
        'selected_language': language,
        'selected_certification': certification,
        'selected_city': city,
        'selected_theater': theater_id,
        'selected_status': status,
        'selected_sort': sort,
        'genres': [g[0] for g in Movie.GENRE_CHOICES],
        'languages': [l[0] for l in Movie.LANGUAGE_CHOICES],
        'certifications': Movie.CERTIFICATION_CHOICES,
        'cities': [c[0] for c in Theater.CITY_CHOICES],
        'theaters': Theater.objects.all(),
    }
    return render(request, 'movies/movie_list.html', context)


def cinema_list_view(request):
    """Public / User-facing Cinemas & Venues directory with live movies per venue."""
    q = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    screen_type = request.GET.get('screen_type', '').strip()

    theaters = Theater.objects.prefetch_related('showtimes__movie').all()
    if q:
        theaters = theaters.filter(
            Q(name__icontains=q) | Q(location__icontains=q) | Q(city__icontains=q)
        )
    if city:
        theaters = theaters.filter(city=city)
    if screen_type:
        theaters = theaters.filter(screen_type=screen_type)

    cinema_cards = []
    map_markers = []
    for t in theaters:
        active_showtimes = [st for st in t.showtimes.all() if st.is_active]
        movies_map = {}
        for st in active_showtimes:
            movies_map.setdefault(st.movie, []).append(st)
        cinema_cards.append(
            {
                'theater': t,
                'movies_showtimes': list(movies_map.items()),
                'showtime_count': len(active_showtimes),
            }
        )
        map_markers.append(
            {
                'id': t.pk,
                'name': t.name,
                'screen_name': t.screen_name,
                'screen_type': t.screen_type,
                'city': t.city,
                'location': t.location,
                'lat': t.latitude,
                'lng': t.longitude,
                'movies_count': len(movies_map),
                'maps_url': t.google_maps_url,
            }
        )

    return render(
        request,
        'movies/cinema_list.html',
        {
            'cinema_cards': cinema_cards,
            'cinemas_json': json.dumps(map_markers),
            'city_coords_json': json.dumps(Theater.CITY_COORDS),
            'q': q,
            'selected_city': city,
            'selected_screen_type': screen_type,
            'cities': [c[0] for c in Theater.CITY_CHOICES],
            'screen_types': [s[0] for s in Theater.SCREEN_TYPES],
        },
    )


def nearby_cinemas_api(request):
    """
    Local Location-Based API:
    GET /api/cinemas/nearby/?lat=12.9716&lng=77.5946
    Computes Haversine distance in km to every cinema and returns nearest-first JSON.
    """
    lat_raw = request.GET.get('lat')
    lng_raw = request.GET.get('lng')
    city = request.GET.get('city', '').strip()

    user_lat = user_lng = None
    if lat_raw is not None and lng_raw is not None:
        try:
            user_lat = float(lat_raw)
            user_lng = float(lng_raw)
        except ValueError:
            return JsonResponse({'error': 'Invalid lat/lng coordinates.'}, status=400)

    theaters = Theater.objects.prefetch_related('showtimes__movie').all()
    if city:
        theaters = theaters.filter(city=city)

    results = []
    for t in theaters:
        active_movies = {st.movie.title for st in t.showtimes.all() if st.is_active}
        dist = (
            _haversine_km(user_lat, user_lng, t.latitude, t.longitude)
            if (user_lat is not None and user_lng is not None and t.latitude is not None and t.longitude is not None)
            else None
        )
        results.append(
            {
                'id': t.pk,
                'name': t.name,
                'screen_name': t.screen_name,
                'screen_type': t.screen_type,
                'city': t.city,
                'location': t.location,
                'latitude': t.latitude,
                'longitude': t.longitude,
                'distance_km': dist,
                'active_movies': sorted(active_movies),
                'maps_url': t.google_maps_url,
            }
        )

    if user_lat is not None and user_lng is not None:
        results.sort(key=lambda item: item['distance_km'] if item['distance_km'] is not None else 999999)

    return JsonResponse(
        {
            'user_location': {'lat': user_lat, 'lng': user_lng} if user_lat is not None else None,
            'count': len(results),
            'cinemas': results,
        }
    )


def movie_detail_view(request, slug):
    movie = get_object_or_404(Movie, slug=slug)
    selected_city = request.GET.get('city', '').strip()
    selected_date = request.GET.get('date', '').strip()

    showtimes_qs = movie.showtimes.select_related('theater').filter(is_active=True)
    available_dates = sorted(set(showtimes_qs.values_list('show_date', flat=True)))
    available_cities = sorted(set(showtimes_qs.values_list('theater__city', flat=True)))

    if selected_city:
        showtimes_qs = showtimes_qs.filter(theater__city=selected_city)
    if selected_date:
        showtimes_qs = showtimes_qs.filter(show_date=selected_date)

    # Group showtimes by Theater for a BookMyShow-style schedule layout
    grouped = defaultdict(list)
    for st in showtimes_qs.order_by('theater__city', 'theater__name', 'show_date', 'show_time'):
        grouped[st.theater].append(st)

    cast_list = [c.strip() for c in movie.cast.split(',') if c.strip()]

    context = {
        'movie': movie,
        'cast_list': cast_list,
        'grouped_showtimes': dict(grouped),
        'available_dates': available_dates,
        'available_cities': available_cities,
        'selected_city': selected_city,
        'selected_date': selected_date,
    }
    return render(request, 'movies/movie_detail.html', context)


# ---------------------------------------------------------------------------
# ADMIN-ONLY MANAGEMENT VIEWS (Protected with @admin_required)
# ---------------------------------------------------------------------------

@admin_required
def admin_dashboard_view(request):
    confirmed_bookings = Booking.objects.filter(status=Booking.STATUS_CONFIRMED)
    total_revenue = confirmed_bookings.aggregate(total=Sum('total_amount'))['total'] or 0
    total_tickets_sold = confirmed_bookings.aggregate(total=Sum('num_tickets'))['total'] or 0

    movies_q = request.GET.get('q', '').strip()
    movies = Movie.objects.all()
    if movies_q:
        movies = movies.filter(Q(title__icontains=movies_q) | Q(genre__icontains=movies_q))

    recent_bookings = (
        Booking.objects.select_related('user', 'showtime__movie', 'showtime__theater')[:8]
    )

    context = {
        'total_movies': Movie.objects.count(),
        'total_theaters': Theater.objects.count(),
        'total_showtimes': Showtime.objects.count(),
        'total_bookings': Booking.objects.count(),
        'confirmed_bookings_count': confirmed_bookings.count(),
        'total_tickets_sold': total_tickets_sold,
        'total_revenue': total_revenue,
        'movies': movies,
        'movies_q': movies_q,
        'recent_bookings': recent_bookings,
    }
    return render(request, 'movies/admin_dashboard.html', context)


@admin_required
def movie_create_view(request):
    if request.method == 'POST':
        form = MovieForm(request.POST)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'Movie "{movie.title}" was added successfully.')
            return redirect('movies:admin_dashboard')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = MovieForm()
    return render(
        request,
        'movies/movie_form.html',
        {'form': form, 'page_title': 'Add New Movie', 'submit_label': 'Create Movie'},
    )


@admin_required
def movie_update_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        form = MovieForm(request.POST, instance=movie)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'Movie "{movie.title}" updated successfully.')
            return redirect('movies:admin_dashboard')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = MovieForm(instance=movie)
    return render(
        request,
        'movies/movie_form.html',
        {
            'form': form,
            'movie': movie,
            'page_title': f'Edit Movie: {movie.title}',
            'submit_label': 'Save Changes',
        },
    )


@admin_required
def movie_delete_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        title = movie.title
        movie.delete()
        messages.success(request, f'Movie "{title}" has been deleted.')
        return redirect('movies:admin_dashboard')
    return render(request, 'movies/confirm_delete.html', {'object': movie, 'object_type': 'Movie', 'cancel_url': 'movies:admin_dashboard'})


@admin_required
def theater_list_view(request):
    city = request.GET.get('city', '').strip()
    theaters = Theater.objects.all()
    if city:
        theaters = theaters.filter(city=city)
    return render(
        request,
        'movies/theater_list.html',
        {
            'theaters': theaters,
            'selected_city': city,
            'cities': [c[0] for c in Theater.CITY_CHOICES],
        },
    )


@admin_required
def theater_create_view(request):
    if request.method == 'POST':
        form = TheaterForm(request.POST)
        if form.is_valid():
            theater = form.save()
            messages.success(request, f'Theater "{theater.name}" added successfully.')
            return redirect('movies:theater_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = TheaterForm()
    return render(
        request,
        'movies/theater_form.html',
        {'form': form, 'page_title': 'Add Theater & Screen', 'submit_label': 'Create Theater'},
    )


@admin_required
def theater_update_view(request, pk):
    theater = get_object_or_404(Theater, pk=pk)
    if request.method == 'POST':
        form = TheaterForm(request.POST, instance=theater)
        if form.is_valid():
            form.save()
            messages.success(request, f'Theater "{theater.name}" updated.')
            return redirect('movies:theater_list')
    else:
        form = TheaterForm(instance=theater)
    return render(
        request,
        'movies/theater_form.html',
        {'form': form, 'page_title': f'Edit Theater: {theater.name}', 'submit_label': 'Save Changes'},
    )


@admin_required
def theater_delete_view(request, pk):
    theater = get_object_or_404(Theater, pk=pk)
    if request.method == 'POST':
        name = str(theater)
        theater.delete()
        messages.success(request, f'Theater "{name}" deleted.')
        return redirect('movies:theater_list')
    return render(request, 'movies/confirm_delete.html', {'object': theater, 'object_type': 'Theater', 'cancel_url': 'movies:theater_list'})


@admin_required
def showtime_list_view(request):
    movie_id = request.GET.get('movie', '').strip()
    city = request.GET.get('city', '').strip()
    showtimes = Showtime.objects.select_related('movie', 'theater').all()
    if movie_id:
        showtimes = showtimes.filter(movie_id=movie_id)
    if city:
        showtimes = showtimes.filter(theater__city=city)
    return render(
        request,
        'movies/showtime_list.html',
        {
            'showtimes': showtimes,
            'movies': Movie.objects.all(),
            'cities': [c[0] for c in Theater.CITY_CHOICES],
            'selected_movie': movie_id,
            'selected_city': city,
        },
    )


@admin_required
def showtime_create_view(request):
    if request.method == 'POST':
        form = ShowtimeForm(request.POST)
        if form.is_valid():
            st = form.save()
            messages.success(request, f'Showtime for "{st.movie.title}" created.')
            return redirect('movies:showtime_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = ShowtimeForm()
    return render(
        request,
        'movies/showtime_form.html',
        {'form': form, 'page_title': 'Schedule Showtime', 'submit_label': 'Create Showtime'},
    )


@admin_required
def showtime_update_view(request, pk):
    showtime = get_object_or_404(Showtime, pk=pk)
    if request.method == 'POST':
        form = ShowtimeForm(request.POST, instance=showtime)
        if form.is_valid():
            form.save()
            messages.success(request, 'Showtime updated successfully.')
            return redirect('movies:showtime_list')
    else:
        form = ShowtimeForm(instance=showtime)
    return render(
        request,
        'movies/showtime_form.html',
        {'form': form, 'page_title': 'Edit Showtime', 'submit_label': 'Save Changes'},
    )


@admin_required
def showtime_delete_view(request, pk):
    showtime = get_object_or_404(Showtime, pk=pk)
    if request.method == 'POST':
        showtime.delete()
        messages.success(request, 'Showtime deleted.')
        return redirect('movies:showtime_list')
    return render(request, 'movies/confirm_delete.html', {'object': showtime, 'object_type': 'Showtime', 'cancel_url': 'movies:showtime_list'})
