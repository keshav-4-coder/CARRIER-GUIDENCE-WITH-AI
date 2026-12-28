from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Q


class Mentor(models.Model):
    class Category(models.TextChoices):
        ACADEMIC = 'Academic Guidance'
        CAREER = 'Career & Skills'
        TECHNOLOGY = 'Technology & Coding'

    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    expertise = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=Category)
    short_bio = models.TextField()
    education = models.CharField(max_length=255, blank=True)
    experience = models.CharField(max_length=100, blank=True)
    rating = models.FloatField(default=0.0)
    total_sessions = models.IntegerField(default=0)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-rating', '-total_sessions', 'full_name']

    def __str__(self):
        return self.full_name

    def refresh_totals(self):
        done = self.bookings.filter(status=Booking.Status.COMPLETED)
        self.total_sessions = done.count()
        self.rating = round(done.aggregate(average=Avg('rating'))['average'] or 0, 1)
        self.save(update_fields=['total_sessions', 'rating', 'updated_at'])


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending'
        CONFIRMED = 'confirmed'
        COMPLETED = 'completed'
        CANCELLED = 'cancelled'

    mentor = models.ForeignKey(Mentor, on_delete=models.CASCADE, related_name='bookings')
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings', null=True
    )
    student_name = models.CharField(max_length=255)
    student_email = models.EmailField()
    booking_date = models.DateField()
    booking_time = models.TimeField()
    topic = models.CharField(max_length=255)
    notes = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=Status, default=Status.PENDING)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-booking_date', '-booking_time']
        constraints = [
            # A cancelled booking frees its time again.
            models.UniqueConstraint(
                fields=['mentor', 'booking_date', 'booking_time'],
                condition=~Q(status='cancelled'),
                name='one_booking_per_slot',
            )
        ]

    def __str__(self):
        return f'{self.student_name} with {self.mentor} on {self.booking_date}'
