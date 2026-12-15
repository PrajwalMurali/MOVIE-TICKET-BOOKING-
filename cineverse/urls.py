from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('bookings/', include('bookings.urls')),
    path('', include('movies.urls')),
]

handler403 = 'accounts.views.permission_denied_view'
handler404 = 'accounts.views.page_not_found_view'
