from django.db import models
from django.contrib.auth.models import User

THEME_CHOICES = (
    ('light', 'Light'),
    ('dark', 'Dark'),
    ('system', 'System Default'),
)

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    department = models.CharField(max_length=100, blank=True, null=True)
    job_title = models.CharField(max_length=100, blank=True, null=True)
    theme_preference = models.CharField(max_length=10, choices=THEME_CHOICES, default='system')

    def __str__(self):
        return f"{self.user.username}'s Profile"