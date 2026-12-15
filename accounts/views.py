from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import ProfileUpdateForm, UserLoginForm, UserRegistrationForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('movies:home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome to CineVerse, {user.first_name or user.username}! Your username is "{user.username}".',
            )
            return redirect('movies:home')
        messages.error(request, 'Please correct the highlighted errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('movies:home')

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            return redirect('movies:home')
        messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = UserLoginForm(request)

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been signed out safely.')
        return redirect('movies:home')
    return redirect('movies:home')


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
        messages.error(request, 'Please fix the errors in your profile form.')
    else:
        form = ProfileUpdateForm(instance=profile, user=request.user)

    user_bookings_count = request.user.bookings.count()
    confirmed_count = request.user.bookings.filter(status='CONFIRMED').count()
    return render(
        request,
        'accounts/profile.html',
        {
            'form': form,
            'profile': profile,
            'user_bookings_count': user_bookings_count,
            'confirmed_count': confirmed_count,
        },
    )


def permission_denied_view(request, exception=None):
    return render(
        request,
        '403.html',
        {
            'reason': 'You do not have permission to access this resource.',
            'requested_path': request.path,
        },
        status=403,
    )


def page_not_found_view(request, exception=None):
    return render(request, '404.html', {'requested_path': request.path}, status=404)
