import re
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile


class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        label='First Name',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Aarav'}),
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
        label='Last Name',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Sharma'}),
    )
    email = forms.EmailField(
        required=True,
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'you@example.com'}),
    )
    phone = forms.CharField(
        max_length=15,
        required=False,
        label='Phone Number',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '10-digit mobile number'}),
    )
    preferred_city = forms.ChoiceField(
        choices=UserProfile.CITY_CHOICES,
        label='Preferred City',
        widget=forms.Select(attrs={'class': 'form-input'}),
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Choose a username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Create a strong password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Confirm your password'})

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not re.match(r'^\+?[0-9\-\s]{7,15}$', phone):
            raise forms.ValidationError('Enter a valid phone number (7 to 15 digits).')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            profile = user.profile
            profile.role = UserProfile.ROLE_USER
            profile.phone = self.cleaned_data.get('phone', '')
            profile.preferred_city = self.cleaned_data.get('preferred_city', 'Bengaluru')
            profile.save()
        return user


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter your username', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Enter your password'}),
    )


class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        label='First Name',
        widget=forms.TextInput(attrs={'class': 'form-input'}),
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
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
        if phone and not re.match(r'^\+?[0-9\-\s]{7,15}$', phone):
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
