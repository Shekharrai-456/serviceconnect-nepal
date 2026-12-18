"""Admin URL routes for provider moderation."""
from django.urls import path
from apps.providers.views import (
    AdminProviderApproveView,
    AdminProviderListView,
    AdminProviderRejectView,
    AdminProviderSuspendView,
)

urlpatterns = [
    path("", AdminProviderListView.as_view(), name="admin-provider-list"),
    path("<int:pk>/approve", AdminProviderApproveView.as_view(), name="admin-provider-approve"),
    path("<int:pk>/reject", AdminProviderRejectView.as_view(), name="admin-provider-reject"),
    path("<int:pk>/suspend", AdminProviderSuspendView.as_view(), name="admin-provider-suspend"),
]
