"""Bookings data models: Booking, BookingImage, BookingStatusHistory."""
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from apps.accounts.models import TimeStampedModel
from apps.providers.models import ProviderProfile
from apps.services.models import PricingType, Service


class BookingStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACCEPTED = "accepted", "Accepted"
    REJECTED = "rejected", "Rejected"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"


class Booking(TimeStampedModel):
    """Service booking request and lifecycle record."""

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    scheduled_at = models.DateTimeField(db_index=True)
    address = models.TextField()
    contact_phone = models.CharField(max_length=20)
    description = models.TextField()
    price_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    pricing_type_snapshot = models.CharField(
        max_length=20,
        choices=PricingType.choices,
    )
    agreed_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    status = models.CharField(
        max_length=20,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING,
        db_index=True,
    )
    flagged_for_review = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["provider", "status"]),
        ]

    def __str__(self):
        return f"Booking #{self.pk} ({self.status})"


class BookingImage(TimeStampedModel):
    """Optional problem description images attached to a booking (max 3)."""

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.URLField()

    def __str__(self):
        return f"BookingImage #{self.pk} for Booking #{self.booking_id}"


class BookingStatusHistory(TimeStampedModel):
    """Audit trail of every booking status transition."""

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name="status_history",
    )
    old_status = models.CharField(max_length=20, choices=BookingStatus.choices, blank=True)
    new_status = models.CharField(max_length=20, choices=BookingStatus.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="booking_status_changes",
    )
    reason = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "booking status histories"
        ordering = ["created_at"]

    def __str__(self):
        return f"Booking #{self.booking_id}: {self.old_status or '(new)'} -> {self.new_status}"
