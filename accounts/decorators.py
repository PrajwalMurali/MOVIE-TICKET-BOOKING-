from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import render


def is_user_admin(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.role == 'ADMIN')


def admin_required(view_func):
    """
    Restricts access strictly to authenticated Admin users.
    - Unauthenticated users are redirected to login with ?next=...
    - Authenticated non-admin users receive an explicit HTTP 403 Access Denied page.
    """
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_user_admin(request.user):
            return render(
                request,
                '403.html',
                {
                    'reason': 'Administrator privileges are required to access this page.',
                    'requested_path': request.path,
                },
                status=403,
            )
        return view_func(request, *args, **kwargs)

    return _wrapped
