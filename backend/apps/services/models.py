"""Services data models: Service, ServiceLocation, ServiceImage."""
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from apps.accounts.models import TimeStampedModel
from apps.categories.models import Category
from apps.providers.models import Location, ProviderProfile


class PricingType(models.TextChoices):
    FIXED = "fixed", "Fixed"
    HOURLY = "hourly", "Hourly"
    STARTING_FROM = "starting_from", "Starting From"


class ServiceStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    PAUSED = "paused", "Paused"
    HIDDEN = "hidden", "Hidden"
    ARCHIVED = "archived", "Archived"


class Service(TimeStampedModel):
    """Service listing offered by a provider."""

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="services",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="services",
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        db_index=True,
    )
    pricing_type = models.CharField(
        max_length=20,
        choices=PricingType.choices,
        default=PricingType.FIXED,
    )
    status = models.CharField(
        max_length=20,
        choices=ServiceStatus.choices,
        default=ServiceStatus.DRAFT,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "status"]),
            models.Index(fields=["status", "price"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.status})"


class ServiceLocation(TimeStampedModel):
    """Locations where a specific service is available."""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="locations",
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="service_locations",
    )

    class Meta:
        unique_together = ("service", "location")

    def __str__(self):
        return f"{self.service.title} @ {self.location}"


class ServiceImage(TimeStampedModel):
    """Images attached to a service listing (max 5 enforced in API/service layer)."""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.URLField()
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self):
        return f"{self.service.title} image #{self.order}"
