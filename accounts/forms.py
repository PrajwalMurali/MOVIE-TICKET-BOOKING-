import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import UserProfile


def _build_username_from_name(name: str) -> str:
    """Convert a user's display name into a clean, unique Django username."""
    cleaned = re.sub(r'\s+', '_', name.strip())
    cleaned = re.sub(r'[^A-Za-z0-9_@+.\-]', '', cleaned)
    if not cleaned:
        cleaned = 'user'
    base = cleaned[:140]
    candidate = base
    counter = 1
    while User.objects.filter(username__iexact=candidate).exists():
        candidate = f'{base}{counter}'
        counter += 1
    return candidate


class UserRegistrationForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        required=True,
        label='Full Name',
        help_text='Your name automatically becomes your username.',
        widget=forms.TextInput(
            attrs={'class': 'form-input', 'placeholder': 'Enter your full name', 'autofocus': True}
        ),
    )
    email = forms.EmailField(
        required=True,
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'you@example.com'}),
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        label='Phone Number',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '10-digit mobile number'}),
    )
    password = forms.CharField(
        min_length=4,
        required=True,
        label='Password',
        help_text='Minimum 4 characters.',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Choose a password (min 4 chars)'}),
    )

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 2:
            raise forms.ValidationError('Please enter your name (at least 2 characters).')
        return name

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists. Please sign in instead.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        digits = re.sub(r'\D', '', phone)
        if len(digits) < 7 or len(digits) > 15:
            raise forms.ValidationError('Enter a valid phone number (7 to 15 digits).')
        return phone

    def save(self):
        name = self.cleaned_data['name']
        email = self.cleaned_data['email']
        phone = self.cleaned_data['phone']
        password = self.cleaned_data['password']

        parts = name.split(None, 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''
        username = _build_username_from_name(name)

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        profile = user.profile
        profile.role = UserProfile.ROLE_USER
        profile.phone = phone
        profile.save()
        return user


class UserLoginForm(forms.Form):
    identifier = forms.CharField(
        label='Name, Username, or Email',
        widget=forms.TextInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Enter your name, username, or email',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(
            attrs={'class': 'form-input', 'placeholder': 'Enter your password'}
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        identifier = (cleaned.get('identifier') or '').strip()
        password = cleaned.get('password') or ''

        if not identifier or not password:
            return cleaned

        # Try exact username, then space->underscore username, then email lookup
        candidates = [identifier]
        normalized = re.sub(r'\s+', '_', identifier)
        if normalized not in candidates:
            candidates.append(normalized)

        user = None
        for uname in candidates:
            matched_obj = User.objects.filter(username__iexact=uname).first()
            if matched_obj:
                user = authenticate(self.request, username=matched_obj.username, password=password)
                if user:
                    break

        if user is None and '@' in identifier:
            matched_obj = User.objects.filter(email__iexact=identifier).first()
            if matched_obj:
                user = authenticate(self.request, username=matched_obj.username, password=password)

        if user is None:
            raise forms.ValidationError('Invalid name/email or password. Please try again.')
        if not user.is_active:
            raise forms.ValidationError('This account is inactive.')

        self.user_cache = user
        return cleaned

    def get_user(self):
        return self.user_cache


class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        label='First Name',
        widget=forms.TextInput(attrs={'class': 'form-input'}),
    )
    last_name = forms.CharField(
        max_length=50,
        required=False,
        label='Last Name',
        widget=forms.TextInput(attrs={'class': 'form-input'}),
    )
    email = forms.EmailField(
        required=True,
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-input'}),
    )

    class Meta:
        model = UserProfile
        fields = ('phone', 'preferred_city')
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '10-digit mobile number'}),
            'preferred_city': forms.Select(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_obj = user
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            digits = re.sub(r'\D', '', phone)
            if len(digits) < 7 or len(digits) > 15:
                raise forms.ValidationError('Enter a valid phone number (7 to 15 digits).')
        return phone

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if self.user_obj:
            self.user_obj.first_name = self.cleaned_data['first_name']
            self.user_obj.last_name = self.cleaned_data['last_name']
            self.user_obj.email = self.cleaned_data['email']
            if commit:
                self.user_obj.save()
        return profile
