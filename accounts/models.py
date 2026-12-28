#It is component in a system that handles user accounts, authentication, and access control

from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.

class User(AbstractUser):
    class Role(models.TextChoices):
        WORKER = 'worker', 'Worker'
        EMPLOYER = 'employer', 'Employer'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.EMPLOYER)
    phone = models.CharField(max_length=15, unique=True)

    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    nid_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    nid_photo = models.ImageField(upload_to='nid_photos/', null=True, blank=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)
    photo_required = models.BooleanField(default=False)
    bio = models.TextField(max_length=300, blank=True)
    email_check_required = models.BooleanField(default=False)
    email_code = models.CharField(max_length=128, blank=True)
    email_code_expires = models.DateTimeField(null=True, blank=True)
    email_code_attempts = models.PositiveSmallIntegerField(default=0)

    approval_status = models.CharField(
        max_length=10,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.APPROVED,
    )

    REQUIRED_FIELDS = ['email', 'phone']

    def __str__(self):
        return f"{self.username} ({self.role})"


# models.py files (like the User model I wrote) are just Python descriptions of what I want my database tables to look like. PostgreSQL doesn't understand Python — it only understands SQL. makemigrations is the translator that bridges this gap.
