from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    ROLE_USER = 'USER'
    ROLE_ADMIN = 'ADMIN'
    ROLE_CHOICES = [
        (ROLE_USER, 'User (Customer)'),
        (ROLE_ADMIN, 'Admin (Theater Manager)'),
    ]

    CITY_CHOICES = [
        ('Bengaluru', 'Bengaluru'),
        ('Mumbai', 'Mumbai'),
        ('New Delhi', 'New Delhi'),
        ('Hyderabad', 'Hyderabad'),
        ('Chennai', 'Chennai'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_USER)
    phone = models.CharField(max_length=15, blank=True)
    preferred_city = models.CharField(max_length=50, choices=CITY_CHOICES, default='Bengaluru')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.ROLE_ADMIN or self.user.is_staff or self.user.is_superuser


@receiver(post_save, sender=User)
def create_or_sync_user_profile(sender, instance, created, **kwargs):
    if created:
        default_role = (
            UserProfile.ROLE_ADMIN
            if (instance.is_staff or instance.is_superuser)
            else UserProfile.ROLE_USER
        )
        UserProfile.objects.get_or_create(user=instance, defaults={'role': default_role})
    else:
        if not hasattr(instance, 'profile'):
            default_role = (
                UserProfile.ROLE_ADMIN
                if (instance.is_staff or instance.is_superuser)
                else UserProfile.ROLE_USER
            )
            UserProfile.objects.get_or_create(user=instance, defaults={'role': default_role})
