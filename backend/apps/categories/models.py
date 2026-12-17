"""Category data model."""
from django.db import models
from apps.accounts.models import TimeStampedModel


class Category(TimeStampedModel):
    """Service category. Categories in use cannot be deleted (enforced via PROTECT)."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.URLField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name
