from .decorators import is_user_admin


def user_role_context(request):
    user = getattr(request, 'user', None)
    is_admin = is_user_admin(user)
    role_label = 'Guest'
    if user and user.is_authenticated:
        role_label = 'Admin' if is_admin else 'User'
    return {
        'is_admin_user': is_admin,
        'user_role_label': role_label,
    }
