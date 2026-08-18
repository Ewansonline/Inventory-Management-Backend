from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    # AbstractUser already provides username, first_name, last_name, email, and password.
    # We can add any enterprise-specific fields we might need later here.
    role = models.CharField(max_length=50, blank=True, null=True)
    
    def __str__(self):
        return self.username
