from django.contrib import admin
from .models import Service, ServiceImage, ServiceLocation


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "provider", "category", "price", "pricing_type", "status", "created_at")
    list_filter = ("status", "pricing_type", "category")
    search_fields = ("title", "provider__business_name")


admin.site.register(ServiceLocation)
admin.site.register(ServiceImage)
