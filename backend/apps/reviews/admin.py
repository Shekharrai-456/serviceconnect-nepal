from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("booking", "rating", "is_hidden", "created_at")
    list_filter = ("rating", "is_hidden")
