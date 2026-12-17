"""Notifications data model."""
from django.conf import settings
from django.db import models
from apps.accounts.models import TimeStampedModel


class Notification(TimeStampedModel):
    """In-app notification for booking changes, reviews, and verification updates."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    type = models.CharField(max_length=50, db_index=True)
    message = models.TextField()
    related_object = models.CharField(max_length=100, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification({self.user.email}, {self.type}, read={self.is_read})"
