from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile with role management."""

    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('user', 'User'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == 'admin'


class Event(models.Model):
    """Webinar/Workshop event model with full scheduling support."""

    EVENT_TYPE_CHOICES = [
        ('webinar', 'Webinar'),
        ('workshop', 'Workshop'),
    ]

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES, default='webinar')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    organizer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='organized_events'
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    max_participants = models.PositiveIntegerField(
        default=100,
        validators=[MinValueValidator(1), MaxValueValidator(10000)]
    )
    meeting_link = models.URLField(blank=True)
    thumbnail = models.ImageField(upload_to='event_thumbnails/', blank=True, null=True)
    is_free = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Event"
        verbose_name_plural = "Events"
        ordering = ['-start_datetime']

    def __str__(self):
        return f"{self.title} ({self.get_event_type_display()})"

    @property
    def is_upcoming(self):
        return self.start_datetime > timezone.now()

    @property
    def registered_count(self):
        return self.registrations.filter(status='confirmed').count()

    @property
    def seats_available(self):
        return self.max_participants - self.registered_count

    @property
    def is_full(self):
        return self.seats_available <= 0

    @property
    def duration_hours(self):
        delta = self.end_datetime - self.start_datetime
        return round(delta.total_seconds() / 3600, 1)

    def get_tags_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]


class Registration(models.Model):
    """Tracks participant registrations for events."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('attended', 'Attended'),
    ]

    participant = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='registrations'
    )
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='registrations'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    registered_at = models.DateTimeField(auto_now_add=True)
    feedback = models.TextField(blank=True)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    certificate_issued = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Registration"
        verbose_name_plural = "Registrations"
        unique_together = ('participant', 'event')  # Prevent duplicate registrations
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.participant.username} → {self.event.title}"


class SessionRecording(models.Model):
    """Stores recordings linked to completed events."""

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='recordings'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    video_file = models.FileField(upload_to='recordings/', blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='uploaded_recordings'
    )
    is_public = models.BooleanField(default=False)
    view_count = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Session Recording"
        verbose_name_plural = "Session Recordings"
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"Recording: {self.title} ({self.event.title})"
