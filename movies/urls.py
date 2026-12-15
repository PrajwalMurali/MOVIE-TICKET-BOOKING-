from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('movies/', views.movie_list_view, name='movie_list'),
    path('cinemas/', views.cinema_list_view, name='cinema_list'),
    path('api/cinemas/nearby/', views.nearby_cinemas_api, name='nearby_cinemas_api'),
    path('movies/manage/', views.admin_dashboard_view, name='admin_dashboard'),
    path('movies/manage/add/', views.movie_create_view, name='movie_create'),
    path('movies/manage/<int:pk>/edit/', views.movie_update_view, name='movie_update'),
    path('movies/manage/<int:pk>/delete/', views.movie_delete_view, name='movie_delete'),
    path('movies/manage/theaters/', views.theater_list_view, name='theater_list'),
    path('movies/manage/theaters/add/', views.theater_create_view, name='theater_create'),
    path('movies/manage/theaters/<int:pk>/edit/', views.theater_update_view, name='theater_update'),
    path('movies/manage/theaters/<int:pk>/delete/', views.theater_delete_view, name='theater_delete'),
    path('movies/manage/showtimes/', views.showtime_list_view, name='showtime_list'),
    path('movies/manage/showtimes/add/', views.showtime_create_view, name='showtime_create'),
    path('movies/manage/showtimes/<int:pk>/edit/', views.showtime_update_view, name='showtime_update'),
    path('movies/manage/showtimes/<int:pk>/delete/', views.showtime_delete_view, name='showtime_delete'),
    path('movies/<slug:slug>/', views.movie_detail_view, name='movie_detail'),
]
