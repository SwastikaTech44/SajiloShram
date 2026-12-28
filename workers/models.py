from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

# Creating models here.

class District(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Municipality(models.Model):
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='municipalities')
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = 'Municipalities'
        unique_together = ('district', 'name')

    def __str__(self):
        return f"{self.name}, {self.district.name}"


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class WorkerProfile(models.Model):
    class NIDStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        VERIFIED = 'verified', 'Verified'
        REJECTED = 'rejected', 'Rejected'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='worker_profile')
    skills = models.ManyToManyField(Skill, related_name='workers')
    daily_rate = models.PositiveIntegerField(help_text='Daily wage in NPR')
    min_wage = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1)])
    max_wage = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1)])
    municipality = models.ForeignKey(Municipality, on_delete=models.SET_NULL, null=True)
    ward_no = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(33)]
    )
    is_available = models.BooleanField(default=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)  # NEW
    audio_intro = models.FileField(upload_to='audio_intros/', blank=True, null=True)
    nid_number = models.CharField(max_length=20, blank=True)
    nid_photo = models.ImageField(upload_to='nid_photos/', blank=True, null=True)
    nid_status = models.CharField(max_length=10, choices=NIDStatus.choices, default=NIDStatus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if (self._state.adding
                and self.user.approval_status == 'approved'
                and self.user.nid_number
                and self.user.nid_photo):
            self.nid_number = self.user.nid_number
            self.nid_photo = self.user.nid_photo
            self.nid_status = self.NIDStatus.VERIFIED
            
        if self._state.adding and self.user.profile_photo:
            self.profile_photo = self.user.profile_photo

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Profile of {self.user.username}"


    def rating_summary(self):
        from jobs.models import Review

        return Review.objects.filter(job__worker=self.user).aggregate(
            average=models.Avg("rating"),
            count=models.Count("id"),
        )

    def recent_reviews(self):
        from jobs.models import Review

        return (
            Review.objects.filter(job__worker=self.user)
            .select_related("reviewer")
            .order_by("-created_at")[:5]
        )