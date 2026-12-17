from django.contrib import admin
from .models import Booking, BookingImage, BookingStatusHistory


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "service", "customer", "provider", "scheduled_at", "status", "flagged_for_review")
    list_filter = ("status", "flagged_for_review")
    search_fields = ("customer__email", "provider__business_name", "service__title")


@admin.register(BookingStatusHistory)
class BookingStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ("booking", "old_status", "new_status", "changed_by", "created_at")
    list_filter = ("new_status",)


admin.site.register(BookingImage)
