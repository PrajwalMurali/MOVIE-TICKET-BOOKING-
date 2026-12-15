import os
from datetime import date, time, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from accounts.models import UserProfile
from bookings.models import Booking
from movies.models import Movie, Showtime, Theater


class Command(BaseCommand):
    help = 'Seed CineVerse database with realistic movies, theaters, showtimes, and demo data.'

    def handle(self, *args, **options):
        today = date.today()

        # 1. Optional demo accounts via environment variables (no hardcoded credentials in repo)
        admin_pw = os.environ.get('SEED_ADMIN_PASSWORD')
        user_pw = os.environ.get('SEED_USER_PASSWORD')

        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@cineverse.local',
                'first_name': 'Cinema',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if admin_pw:
            admin_user.set_password(admin_pw)
            admin_user.save()
        admin_user.profile.role = UserProfile.ROLE_ADMIN
        admin_user.profile.preferred_city = 'Bengaluru'
        admin_user.profile.save()

        demo_user, _ = User.objects.get_or_create(
            username='aarav',
            defaults={
                'email': 'aarav@cineverse.local',
                'first_name': 'Aarav',
                'last_name': 'Mehta',
            },
        )
        if user_pw:
            demo_user.set_password(user_pw)
            demo_user.save()
        demo_user.profile.role = UserProfile.ROLE_USER
        demo_user.profile.preferred_city = 'Bengaluru'
        demo_user.profile.phone = '9876543210'
        demo_user.profile.save()

        # 2. Movies
        movies_data = [
            {
                'title': 'Dune: Horizon Protocol',
                'genre': 'Sci-Fi',
                'language': 'English',
                'duration_mins': 166,
                'certification': 'UA',
                'rating': Decimal('9.1'),
                'release_date': today - timedelta(days=14),
                'director': 'Denis Villeneuve',
                'cast': 'Timothee Chalamet, Zendaya, Rebecca Ferguson, Javier Bardem',
                'synopsis': 'Across the shifting sands of Arrakis, a fragile alliance faces a galactic reckoning as ancient prophecies collide with interstellar ambition in an IMAX sensory epic.',
                'poster_url': 'https://images.unsplash.com/photo-1534447677768-be436bb09401?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': True,
            },
            {
                'title': 'Midnight in Bengaluru',
                'genre': 'Thriller',
                'language': 'Kannada',
                'duration_mins': 138,
                'certification': 'UA',
                'rating': Decimal('8.8'),
                'release_date': today - timedelta(days=9),
                'director': 'Hemanth M. Rao',
                'cast': 'Rakshit Shetty, Rukmini Vasanth, Achyuth Kumar',
                'synopsis': 'When a late-night radio host receives an encrypted call from a missing tech founder, she has until dawn to untangle a city-wide conspiracy across rain-soaked streets.',
                'poster_url': 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': False,
            },
            {
                'title': 'Velocity Zero',
                'genre': 'Action',
                'language': 'Hindi',
                'duration_mins': 152,
                'certification': 'UA',
                'rating': Decimal('8.5'),
                'release_date': today - timedelta(days=5),
                'director': 'Siddharth Anand',
                'cast': 'Hrithik Roshan, Deepika Padukone, Anil Kapoor',
                'synopsis': 'An elite test pilot and an aerospace engineer race against a runaway orbital satellite in a high-altitude rescue mission packed with practical stunt choreography.',
                'poster_url': 'https://images.unsplash.com/photo-1478720568477-152d9b164e26?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': False,
            },
            {
                'title': 'The Glass Orchestra',
                'genre': 'Drama',
                'language': 'English',
                'duration_mins': 129,
                'certification': 'U',
                'rating': Decimal('8.7'),
                'release_date': today - timedelta(days=20),
                'director': 'Damien Chazelle',
                'cast': 'Emma Stone, Dev Patel, Saoirse Ronan',
                'synopsis': 'A young conductor struggling with sudden hearing loss rebuilds a forgotten symphony hall in Vienna, discovering a radical new way to experience sound.',
                'poster_url': 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1507676184212-d03ab07a01bf?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': False,
            },
            {
                'title': 'Monsoon Express',
                'genre': 'Comedy',
                'language': 'Malayalam',
                'duration_mins': 134,
                'certification': 'U',
                'rating': Decimal('8.9'),
                'release_date': today - timedelta(days=4),
                'director': 'Basil Joseph',
                'cast': 'Fahadh Faasil, Nazriya Nazim, Soubin Shahir',
                'synopsis': 'Four estranged cousins board an overnight sleeper train through the Western Ghats to recover a lost heirloom, turning a quiet journey into joyful chaos.',
                'poster_url': 'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': False,
            },
            {
                'title': 'Kaveri Chronicles',
                'genre': 'Adventure',
                'language': 'Tamil',
                'duration_mins': 158,
                'certification': 'UA',
                'rating': Decimal('8.4'),
                'release_date': today - timedelta(days=11),
                'director': 'Mani Ratnam',
                'cast': 'Vikram, Trisha Krishnan, Karthi',
                'synopsis': 'A sweeping historical expedition along the ancient river trade routes where cartographers and mariners uncover a sunken maritime citadel.',
                'poster_url': 'https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1518676590629-3dcbd9c5a5c9?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': True,
                'is_featured': False,
            },
            {
                'title': 'Starlight Kingdoms',
                'genre': 'Animation',
                'language': 'English',
                'duration_mins': 112,
                'certification': 'U',
                'rating': Decimal('8.6'),
                'release_date': today + timedelta(days=18),
                'director': 'Makoto Shinkai',
                'cast': 'Florence Pugh, Jacob Tremblay, Awkwafina',
                'synopsis': 'Two siblings discover a lantern map that opens floating observatories above the clouds, sparking a luminous coming-of-age odyssey.',
                'poster_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1462331940025-496dfbfc7564?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': False,
                'is_featured': False,
            },
            {
                'title': 'Echoes of the Observatory',
                'genre': 'Sci-Fi',
                'language': 'Telugu',
                'duration_mins': 146,
                'certification': 'UA',
                'rating': Decimal('8.3'),
                'release_date': today + timedelta(days=25),
                'director': 'Nag Ashwin',
                'cast': 'Nani, Mrunal Thakur, Rana Daggubati',
                'synopsis': 'A radio astronomer in Hyderabad intercepts a recurring acoustic signal dated thirty years in the future, forcing a race to rewrite tomorrow.',
                'poster_url': 'https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?auto=format&fit=crop&w=600&q=80',
                'backdrop_url': 'https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?auto=format&fit=crop&w=1400&q=80',
                'trailer_url': 'https://www.youtube.com/',
                'is_now_showing': False,
                'is_featured': False,
            },
        ]

        movies = []
        for data in movies_data:
            movie, _ = Movie.objects.update_or_create(title=data['title'], defaults=data)
            movies.append(movie)

        # 3. Theaters
        theaters_data = [
            {
                'name': 'PVR IMAX Orion Mall',
                'city': 'Bengaluru',
                'location': 'Rajajinagar, Dr. Rajkumar Road',
                'screen_name': 'Audi 1 (IMAX)',
                'screen_type': 'IMAX',
                'total_rows': 6,
                'seats_per_row': 10,
                'latitude': 13.0110,
                'longitude': 77.5550,
            },
            {
                'name': 'INOX Forum Rex Walk',
                'city': 'Bengaluru',
                'location': 'Brigade Road, Shanthala Nagar',
                'screen_name': 'Screen 2',
                'screen_type': 'Dolby Atmos',
                'total_rows': 6,
                'seats_per_row': 10,
                'latitude': 12.9752,
                'longitude': 77.6068,
            },
            {
                'name': 'Cinepolis Phoenix Palladium',
                'city': 'Mumbai',
                'location': 'Lower Parel, Senapati Bapat Marg',
                'screen_name': 'Screen 4DX',
                'screen_type': '4DX',
                'total_rows': 5,
                'seats_per_row': 10,
                'latitude': 18.9949,
                'longitude': 72.8258,
            },
            {
                'name': 'PVR Director\'s Cut Ambience',
                'city': 'New Delhi',
                'location': 'Vasant Kunj, Nelson Mandela Marg',
                'screen_name': 'Luxe Screen 1',
                'screen_type': 'Dolby Atmos',
                'total_rows': 5,
                'seats_per_row': 8,
                'latitude': 28.5403,
                'longitude': 77.1553,
            },
            {
                'name': 'AMB Cinemas Gachibowli',
                'city': 'Hyderabad',
                'location': 'Sarath City Capital Mall',
                'screen_name': 'Screen 3',
                'screen_type': 'IMAX',
                'total_rows': 6,
                'seats_per_row': 10,
                'latitude': 17.4589,
                'longitude': 78.3637,
            },
        ]

        theaters = []
        for tdata in theaters_data:
            theater, _ = Theater.objects.update_or_create(
                name=tdata['name'],
                city=tdata['city'],
                screen_name=tdata['screen_name'],
                defaults=tdata,
            )
            theaters.append(theater)

        # 4. Showtimes across today and next 2 days
        now_showing_movies = [m for m in movies if m.is_now_showing]
        slots = [
            (time(11, 30), Decimal('240.00')),
            (time(15, 0), Decimal('290.00')),
            (time(18, 45), Decimal('350.00')),
            (time(21, 30), Decimal('320.00')),
        ]

        showtimes = []
        for day_offset in range(3):
            show_date = today + timedelta(days=day_offset)
            for t_idx, theater in enumerate(theaters):
                for s_idx, (st_time, base_price) in enumerate(slots[:3]):
                    movie = now_showing_movies[(t_idx + s_idx + day_offset) % len(now_showing_movies)]
                    price = base_price + (Decimal('100.00') if theater.screen_type == 'IMAX' else Decimal('0.00'))
                    st, _ = Showtime.objects.update_or_create(
                        theater=theater,
                        show_date=show_date,
                        show_time=st_time,
                        defaults={
                            'movie': movie,
                            'ticket_price': price,
                            'is_active': True,
                        },
                    )
                    showtimes.append(st)

        # 5. Sample initial bookings so seat maps already show realistic occupancy
        if not Booking.objects.exists() and showtimes:
            Booking.objects.create(
                user=demo_user,
                showtime=showtimes[0],
                seat_numbers='C4,C5,C6',
                customer_name='Aarav Mehta',
                customer_email='aarav@cineverse.local',
                special_requests='Caramel popcorn combo',
                status=Booking.STATUS_CONFIRMED,
            )
            Booking.objects.create(
                user=demo_user,
                showtime=showtimes[1],
                seat_numbers='D5,D6',
                customer_name='Aarav Mehta',
                customer_email='aarav@cineverse.local',
                special_requests='Aisle seats preferred',
                status=Booking.STATUS_CONFIRMED,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {len(movies)} movies, {len(theaters)} theaters, {len(showtimes)} showtimes.'
            )
        )
