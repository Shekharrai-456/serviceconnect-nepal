"""Favorites data model."""
from django.conf import settings
from django.db import models
from apps.accounts.models import TimeStampedModel
from apps.providers.models import ProviderProfile


class Favorite(TimeStampedModel):
    """Customer's saved favorite provider (unique customer + provider pair)."""

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="favorited_by",
    )

    class Meta:
        unique_together = ("customer", "provider")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer.email} -> {self.provider.business_name}"
