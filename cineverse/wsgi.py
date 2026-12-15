"""
WSGI config for cineverse project.
Exposes `application` (standard WSGI) and `app` (Vercel Python runtime).
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cineverse.settings')

application = get_wsgi_application()
app = application
