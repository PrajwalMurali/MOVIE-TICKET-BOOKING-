from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('showtime/<int:showtime_id>/book/', views.select_seats_view, name='select_seats'),
    path('my-bookings/', views.my_bookings_view, name='my_bookings'),
    path('manage/', views.admin_booking_list_view, name='admin_booking_list'),
    path('<int:pk>/', views.booking_detail_view, name='booking_detail'),
    path('<int:pk>/edit/', views.booking_update_view, name='booking_update'),
    path('<int:pk>/cancel/', views.booking_cancel_view, name='booking_cancel'),
    path('<int:pk>/delete/', views.booking_delete_view, name='booking_delete'),
]
