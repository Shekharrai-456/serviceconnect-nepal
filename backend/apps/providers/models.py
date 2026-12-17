"""Providers data models: ProviderProfile, VerificationDocument, Location, ServiceArea, Availability."""
from django.conf import settings
from django.db import models
from apps.accounts.models import TimeStampedModel


class VerificationStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING = "pending", "Pending"
    VERIFIED = "verified", "Verified"
    REJECTED = "rejected", "Rejected"
    SUSPENDED = "suspended", "Suspended"


class DocumentType(models.TextChoices):
    CITIZENSHIP = "citizenship", "Citizenship Certificate"
    NATIONAL_ID = "national_id", "National ID"
    PASSPORT = "passport", "Passport"
    DRIVING_LICENCE = "driving_licence", "Driving Licence"
    BUSINESS_REG = "business_reg", "Business Registration"
    PAN = "pan", "PAN"


class Location(TimeStampedModel):
    """Nepal administrative location hierarchy."""

    province = models.CharField(max_length=100, db_index=True)
    district = models.CharField(max_length=100, db_index=True)
    municipality = models.CharField(max_length=150)
    area = models.CharField(max_length=150, blank=True)

    class Meta:
        unique_together = ("province", "district", "municipality", "area")
        ordering = ["province", "district", "municipality", "area"]

    def __str__(self):
        parts = [self.district, self.municipality, self.area]
        return ", ".join(p for p in parts if p)


class ProviderProfile(TimeStampedModel):
    """Profile and verification state for a service provider."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="provider_profile",
    )
    business_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    photo = models.URLField(blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.DRAFT,
        db_index=True,
    )
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return f"{self.business_name} ({self.verification_status})"


class VerificationDocument(TimeStampedModel):
    """Private identity or business document uploaded by a provider."""

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="verification_documents",
    )
    type = models.CharField(max_length=30, choices=DocumentType.choices)
    private_file_ref = models.CharField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider.business_name} - {self.type}"


class ProviderServiceArea(TimeStampedModel):
    """Locations where a provider operates."""

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="service_areas",
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="provider_areas",
    )

    class Meta:
        unique_together = ("provider", "location")

    def __str__(self):
        return f"{self.provider.business_name} @ {self.location}"


class Availability(TimeStampedModel):
    """Provider weekly working hours (0=Monday .. 6=Sunday)."""

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name="availabilities",
    )
    weekday = models.PositiveSmallIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ["weekday", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(weekday__gte=0, weekday__lte=6),
                name="availability_valid_weekday",
            ),
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F("start_time")),
                name="availability_end_after_start",
            ),
        ]

    def __str__(self):
        return f"{self.provider.business_name} day={self.weekday} {self.start_time}-{self.end_time}"
