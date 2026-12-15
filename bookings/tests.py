from datetime import date, time
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from accounts.models import UserProfile
from bookings.models import Booking
from movies.models import Movie, Showtime, Theater


class CineVerseFullStackTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='test_admin',
            email='admin@test.com',
            password='AdminPass123!',
            is_staff=True,
        )
        self.admin_user.profile.role = UserProfile.ROLE_ADMIN
        self.admin_user.profile.save()

        self.regular_user = User.objects.create_user(
            username='test_user',
            email='user@test.com',
            password='UserPass123!',
        )
        self.other_user = User.objects.create_user(
            username='other_user',
            email='other@test.com',
            password='OtherPass123!',
        )

        self.movie = Movie.objects.create(
            title='Inception Test',
            genre='Sci-Fi',
            language='English',
            duration_mins=148,
            certification='UA',
            rating=Decimal('9.0'),
            release_date=date.today(),
            director='Christopher Nolan',
            cast='Leonardo DiCaprio',
            synopsis='Dream heist thriller.',
            is_now_showing=True,
            is_featured=True,
        )
        self.theater = Theater.objects.create(
            name='PVR Test',
            city='Bengaluru',
            location='MG Road',
            screen_name='Screen 1',
            screen_type='IMAX',
            total_rows=5,
            seats_per_row=8,
        )
        self.showtime = Showtime.objects.create(
            movie=self.movie,
            theater=self.theater,
            show_date=date.today(),
            show_time=time(19, 30),
            ticket_price=Decimal('300.00'),
        )

    def test_public_pages_and_search_filtering(self):
        self.assertEqual(self.client.get(reverse('movies:home')).status_code, 200)
        res = self.client.get(reverse('movies:movie_list'), {'q': 'Inception', 'genre': 'Sci-Fi'})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Inception Test')
        self.assertEqual(self.client.get(reverse('movies:movie_detail', args=[self.movie.slug])).status_code, 200)

    def test_rbac_blocks_regular_user_from_admin_pages(self):
        # Anonymous redirects to login
        res = self.client.get(reverse('movies:admin_dashboard'))
        self.assertEqual(res.status_code, 302)

        # Authenticated regular user gets explicit 403 Access Denied
        self.client.login(username='test_user', password='UserPass123!')
        res = self.client.get(reverse('movies:admin_dashboard'))
        self.assertEqual(res.status_code, 403)
        res_create = self.client.get(reverse('movies:movie_create'))
        self.assertEqual(res_create.status_code, 403)

        # Admin gets 200 OK
        self.client.login(username='test_admin', password='AdminPass123!')
        res_admin = self.client.get(reverse('movies:admin_dashboard'))
        self.assertEqual(res_admin.status_code, 200)

    def test_booking_crud_and_ownership_protection(self):
        self.client.login(username='test_user', password='UserPass123!')
        # Create booking
        res = self.client.post(
            reverse('bookings:select_seats', args=[self.showtime.pk]),
            {
                'seat_numbers': 'B2,B3',
                'customer_name': 'Test User',
                'customer_email': 'user@test.com',
                'special_requests': 'Popcorn',
            },
        )
        self.assertEqual(res.status_code, 302)
        booking = Booking.objects.get(user=self.regular_user)
        self.assertEqual(booking.num_tickets, 2)
        self.assertEqual(booking.total_amount, Decimal('600.00'))

        # Prevent double booking same seat
        res_dup = self.client.post(
            reverse('bookings:select_seats', args=[self.showtime.pk]),
            {
                'seat_numbers': 'B2',
                'customer_name': 'Test User',
                'customer_email': 'user@test.com',
            },
        )
        self.assertEqual(res_dup.status_code, 200)
        self.assertContains(res_dup, 'already booked')

        # Other user cannot view/edit/delete this booking -> 403
        self.client.login(username='other_user', password='OtherPass123!')
        self.assertEqual(self.client.get(reverse('bookings:booking_detail', args=[booking.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('bookings:booking_update', args=[booking.pk])).status_code, 403)

        # Owner can update and delete
        self.client.login(username='test_user', password='UserPass123!')
        res_upd = self.client.post(
            reverse('bookings:booking_update', args=[booking.pk]),
            {
                'seat_numbers': 'B2,B3,B4',
                'customer_name': 'Test User Updated',
                'customer_email': 'user@test.com',
                'special_requests': 'Extra butter',
            },
        )
        self.assertEqual(res_upd.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.num_tickets, 3)

        res_del = self.client.post(reverse('bookings:booking_delete', args=[booking.pk]))
        self.assertEqual(res_del.status_code, 302)
        self.assertFalse(Booking.objects.filter(pk=booking.pk).exists())

    def test_multi_user_registration_venue_browsing_and_admin_cinema_crud(self):
        # 1. Multiple people register with minimal fields (Name, Email, Phone, Password)
        for full_name, expected_uname, email in [
            ('Alice', 'Alice', 'alice@test.com'),
            ('Bob Viewer', 'Bob_Viewer', 'bob@test.com'),
        ]:
            self.client.logout()
            res = self.client.post(
                reverse('accounts:register'),
                {
                    'name': full_name,
                    'email': email,
                    'phone': '9876543210',
                    'password': '1234',
                },
            )
            self.assertEqual(res.status_code, 302)
            created_user = User.objects.get(username=expected_uname)
            self.assertEqual(created_user.profile.role, UserProfile.ROLE_USER)
            self.assertFalse(created_user.is_staff)

            # Verify logout & re-login using Name OR Email
            self.client.post(reverse('accounts:logout'))
            login_res = self.client.post(
                reverse('accounts:login'),
                {'identifier': full_name, 'password': '1234'},
            )
            self.assertEqual(login_res.status_code, 302)

            # Registered user can browse Cinemas & Venues and filter movies by venue
            cinemas_res = self.client.get(reverse('movies:cinema_list'))
            self.assertEqual(cinemas_res.status_code, 200)
            self.assertContains(cinemas_res, 'PVR Test')

            venue_movies_res = self.client.get(
                reverse('movies:movie_list'), {'theater': self.theater.pk}
            )
            self.assertEqual(venue_movies_res.status_code, 200)
            self.assertContains(venue_movies_res, 'Inception Test')

            # Registered user CANNOT add or delete cinemas (403 Access Denied)
            self.assertEqual(self.client.get(reverse('movies:theater_create')).status_code, 403)
            self.assertEqual(
                self.client.post(reverse('movies:theater_delete', args=[self.theater.pk])).status_code,
                403,
            )

        # 2. Single Admin can add a cinema and delete a cinema
        self.client.login(username='test_admin', password='AdminPass123!')
        add_res = self.client.post(
            reverse('movies:theater_create'),
            {
                'name': 'IMAX Galaxy Mall',
                'city': 'Mumbai',
                'location': 'Bandra West',
                'screen_name': 'Screen 1',
                'screen_type': 'IMAX',
                'total_rows': 6,
                'seats_per_row': 10,
            },
        )
        self.assertEqual(add_res.status_code, 302)
        new_cinema = Theater.objects.get(name='IMAX Galaxy Mall')

        del_res = self.client.post(reverse('movies:theater_delete', args=[new_cinema.pk]))
        self.assertEqual(del_res.status_code, 302)
        self.assertFalse(Theater.objects.filter(pk=new_cinema.pk).exists())

    def test_nearby_cinemas_location_api(self):
        res = self.client.get(
            reverse('movies:nearby_cinemas_api'),
            {'lat': '12.9716', 'lng': '77.5946'},
        )
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertEqual(payload['count'], 1)
        self.assertEqual(payload['cinemas'][0]['name'], 'PVR Test')
        self.assertIsNotNone(payload['cinemas'][0]['distance_km'])
        self.assertIn('google.com/maps/dir', payload['cinemas'][0]['maps_url'])
