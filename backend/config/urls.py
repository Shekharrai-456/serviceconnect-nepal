"""Root URL configuration for ServiceConnect."""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from apps.providers.views import LocationListView


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """Lightweight health check endpoint for staging/production readiness."""
    return Response({"status": "ok", "service": "serviceconnect-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health_check, name="health-check"),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/providers/", include("apps.providers.urls")),
    path("api/v1/locations", LocationListView.as_view(), name="location-list"),
    path("api/v1/admin/providers/", include("apps.providers.admin_urls")),
]
