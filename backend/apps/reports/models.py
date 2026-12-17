"""Reports data model."""
from django.conf import settings
from django.db import models
from apps.accounts.models import TimeStampedModel


class ReportTargetType(models.TextChoices):
    USER = "user", "User"
    SERVICE = "service", "Service"
    BOOKING = "booking", "Booking"
    REVIEW = "review", "Review"


class ReportStatus(models.TextChoices):
    OPEN = "open", "Open"
    RESOLVED = "resolved", "Resolved"
    DISMISSED = "dismissed", "Dismissed"


class Report(TimeStampedModel):
    """User-filed moderation report against a user, service, booking, or review."""

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports_filed",
    )
    target_type = models.CharField(max_length=20, choices=ReportTargetType.choices, db_index=True)
    target_id = models.PositiveBigIntegerField()
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=ReportStatus.choices,
        default=ReportStatus.OPEN,
        db_index=True,
    )
    resolution = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["target_type", "target_id"]),
        ]

    def __str__(self):
        return f"Report #{self.pk} ({self.target_type}:{self.target_id} - {self.status})"
