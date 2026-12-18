"""URL routes for provider endpoints."""
from django.urls import path
from apps.providers.views import (
    ProviderDocumentUploadView,
    ProviderMeView,
    ProviderPublicDetailView,
    ProviderPublicListView,
    ProviderSubmitVerificationView,
)

urlpatterns = [
    path("", ProviderPublicListView.as_view(), name="provider-list"),
    path("me", ProviderMeView.as_view(), name="provider-me"),
    path("me/documents", ProviderDocumentUploadView.as_view(), name="provider-documents"),
    path("me/submit", ProviderSubmitVerificationView.as_view(), name="provider-submit"),
    path("<int:pk>", ProviderPublicDetailView.as_view(), name="provider-detail"),
]
