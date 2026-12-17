"""Reviews data model."""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from apps.accounts.models import TimeStampedModel
from apps.bookings.models import Booking


class Review(TimeStampedModel):
    """Customer review for a completed booking (1:1, rating 1-5)."""

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="review",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    is_hidden = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name="review_rating_between_1_and_5",
            )
        ]

    def __str__(self):
        return f"Review for Booking #{self.booking_id} ({self.rating}/5)"
