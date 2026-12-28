from django.conf import settings
from django.db import models


class Message(models.Model):
    """One turn of a student's conversation with the AI mentor."""

    class Role(models.TextChoices):
        STUDENT = 'user', 'Student'
        MENTOR = 'assistant', 'Mentor'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=Role)
    text = models.TextField()
    roadmap = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.get_role_display()}: {self.text[:60]}'


class Roadmap(models.Model):
    """The roadmap a student is following. They keep one per career."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='roadmaps')
    career = models.CharField(max_length=120)
    content = models.JSONField()
    done_steps = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [models.UniqueConstraint(fields=['user', 'career'], name='one_roadmap_per_career')]

    def __str__(self):
        return f'{self.career} for {self.user}'
