# CineVerse — Movie Ticket Booking System

- **Student Registration Number:** `2648046` (Roll No. `46`)
- **Allotted Topic:** Movie Ticket Booking
- **Tech Stack:** Django 5, HTML5, CSS3, Vanilla JavaScript, SQLite3, WhiteNoise (Vercel Deployment)

---

## 1. Purpose & Overview

**CineVerse** is a full-stack Movie Ticket Booking web application built with Django and SQLite. Inspired by modern cinema platforms (BookMyShow / Fandango), it enables moviegoers to discover movies, filter showtimes by city/date/genre/language, select seats on a live interactive cinema hall seat map, and manage digital e-ticket passes — while giving theater administrators a dedicated role-protected management console for full CRUD control over movies, theaters, showtimes, and bookings.

---

## 2. Key Features

- **Home Dashboard & Navigation:** Featured hero premiere banner, live KPI stats (Now Showing, Partner Screens, Open Showtimes, Confirmed Bookings), quick search/filter bar, upcoming showtimes table, and recent user tickets.
- **Modular 3-App Django Architecture:**
  - `accounts`: User registration, login, logout, profile management, `UserProfile` role model (`ADMIN` / `USER`), custom `@admin_required` RBAC decorator, and context processor.
  - `movies`: `Movie`, `Theater`, and `Showtime` models, search & multi-criteria filtering, movie detail schedule grouped by theater, and Admin CRUD console.
  - `bookings`: `Booking` model with unique booking codes (`CV-XXXXXX`), interactive seat-map selection with real-time double-booking prevention, digital printable E-Ticket Pass, and user/admin booking CRUD.
- **Role-Based Access Control (RBAC) & Security:**
  - Two distinct roles: **Admin** and **User**.
  - Direct URL access to `/movies/manage/...` or `/bookings/manage/` by non-admin users returns an explicit **HTTP 403 Access Denied** page (`403.html`).
  - Booking detail, edit, cancel, and delete views enforce strict ownership checks (`booking.user == request.user` or Admin).
  - CSRF protection on all forms and POST-only logout/cancel/delete actions.
  - No hardcoded secrets or passwords in source code (environment-driven `DJANGO_SECRET_KEY`).
- **Search & Filtering:** Search movies by title, director, cast, or synopsis; filter by genre, language, city, status, and sort by rating/release date/title. Search & status-filter bookings in both My Bookings and Admin Bookings.

---

## 3. Database Schema (SQLite)

1. **`accounts.UserProfile`** (OneToOne -> `auth.User`): `role` (`USER` / `ADMIN`), `phone`, `preferred_city`, `created_at`
2. **`movies.Movie`**: `title`, `slug`, `genre`, `language`, `duration_mins`, `certification`, `rating`, `release_date`, `director`, `cast`, `synopsis`, `poster_url`, `backdrop_url`, `trailer_url`, `is_now_showing`, `is_featured`
3. **`movies.Theater`**: `name`, `city`, `location`, `screen_name`, `screen_type`, `total_rows`, `seats_per_row`
4. **`movies.Showtime`** (FK -> `Movie`, FK -> `Theater`): `show_date`, `show_time`, `ticket_price`, `is_active`
5. **`bookings.Booking`** (FK -> `auth.User`, FK -> `Showtime`): `booking_code`, `seat_numbers`, `num_tickets`, `total_amount`, `status`, `customer_name`, `customer_email`, `special_requests`, `booked_at`, `updated_at`

---

## 4. Local Setup & Run Instructions

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Apply migrations (db.sqlite3 is already pre-seeded in the repository)
python manage.py migrate

# 3. (Optional) Re-seed sample movies, theaters, and showtimes
python manage.py seed_data

# 4. Run automated tests
python manage.py test

# 5. Start the development server
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## 5. Live Deployment

- **Public URL:** *(Deploying to Vercel — will be updated immediately upon deployment)*

---

## 6. Individual Modification Note

*(To be updated with the specific modification assigned by the examiner during the practical examination.)*
