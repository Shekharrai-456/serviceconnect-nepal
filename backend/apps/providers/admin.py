from django.contrib import admin
from .models import (
    Availability,
    Location,
    ProviderProfile,
    ProviderServiceArea,
    VerificationDocument,
)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("province", "district", "municipality", "area")
    list_filter = ("province", "district")
    search_fields = ("district", "municipality", "area")


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ("business_name", "user", "verification_status", "experience_years", "created_at")
    list_filter = ("verification_status",)
    search_fields = ("business_name", "user__email", "user__name")


@admin.register(VerificationDocument)
class VerificationDocumentAdmin(admin.ModelAdmin):
    list_display = ("provider", "type", "uploaded_at")
    list_filter = ("type",)


admin.site.register(ProviderServiceArea)
admin.site.register(Availability)
