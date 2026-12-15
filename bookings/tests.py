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
