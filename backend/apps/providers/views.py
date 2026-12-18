"""Views for public providers, provider self-management, and admin verification."""
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole, IsProvider
from apps.providers.models import Location, ProviderProfile, VerificationDocument, VerificationStatus
from apps.providers.serializers import (
    AdminProviderSerializer,
    AdminRejectSerializer,
    LocationSerializer,
    ProviderMeSerializer,
    ProviderPublicSerializer,
    VerificationDocumentSerializer,
    VerificationDocumentUploadSerializer,
)
from apps.providers.services import (
    approve_provider,
    reject_provider,
    submit_provider_for_verification,
    suspend_provider,
)
from apps.providers.storage import upload_private_document, validate_upload_file


class LocationListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = LocationSerializer
    queryset = Location.objects.all()
    pagination_class = None


class ProviderPublicListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProviderPublicSerializer

    def get_queryset(self):
        return (
            ProviderProfile.objects.filter(verification_status=VerificationStatus.VERIFIED)
            .select_related("user")
            .prefetch_related("service_areas__location", "availabilities")
            .order_by("-created_at")
        )


class ProviderPublicDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProviderPublicSerializer

    def get_queryset(self):
        return (
            ProviderProfile.objects.filter(verification_status=VerificationStatus.VERIFIED)
            .select_related("user")
            .prefetch_related("service_areas__location", "availabilities")
        )


class ProviderMeView(APIView):
    permission_classes = [IsProvider]

    def get(self, request):
        profile = get_object_or_404(
            ProviderProfile.objects.select_related("user").prefetch_related(
                "service_areas__location", "availabilities", "verification_documents"
            ),
            user=request.user,
        )
        return Response(ProviderMeSerializer(profile).data, status=status.HTTP_200_OK)

    def patch(self, request):
        profile = get_object_or_404(ProviderProfile, user=request.user)
        serializer = ProviderMeSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        profile.refresh_from_db()
        return Response(ProviderMeSerializer(profile).data, status=status.HTTP_200_OK)


class ProviderDocumentUploadView(APIView):
    permission_classes = [IsProvider]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        profile = get_object_or_404(ProviderProfile, user=request.user)
        serializer = VerificationDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data["file"]
        ext = validate_upload_file(uploaded_file)
        private_ref = upload_private_document(uploaded_file, profile.pk, ext)

        doc = VerificationDocument.objects.create(
            provider=profile,
            type=serializer.validated_data["type"],
            private_file_ref=private_ref,
        )
        return Response(
            VerificationDocumentSerializer(doc).data,
            status=status.HTTP_201_CREATED,
        )


class ProviderSubmitVerificationView(APIView):
    permission_classes = [IsProvider]

    def post(self, request):
        profile = get_object_or_404(ProviderProfile.objects.select_related("user"), user=request.user)
        updated = submit_provider_for_verification(profile)
        return Response(ProviderMeSerializer(updated).data, status=status.HTTP_200_OK)


class AdminProviderListView(generics.ListAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminProviderSerializer

    def get_queryset(self):
        qs = (
            ProviderProfile.objects.select_related("user")
            .prefetch_related("service_areas__location", "availabilities", "verification_documents")
            .order_by("-created_at")
        )
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(verification_status=status_filter)
        return qs


class AdminProviderApproveView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk: int):
        profile = get_object_or_404(ProviderProfile.objects.select_related("user"), pk=pk)
        updated = approve_provider(profile)
        return Response(AdminProviderSerializer(updated).data, status=status.HTTP_200_OK)


class AdminProviderRejectView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk: int):
        profile = get_object_or_404(ProviderProfile.objects.select_related("user"), pk=pk)
        serializer = AdminRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = reject_provider(profile, serializer.validated_data["reason"])
        return Response(AdminProviderSerializer(updated).data, status=status.HTTP_200_OK)


class AdminProviderSuspendView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk: int):
        profile = get_object_or_404(ProviderProfile.objects.select_related("user"), pk=pk)
        result = suspend_provider(profile, request.user)
        return Response(
            {
                "provider": AdminProviderSerializer(result["provider"]).data,
                "hidden_services": result["hidden_services"],
                "cancelled_pending_bookings": result["cancelled_pending_bookings"],
                "flagged_accepted_bookings": result["flagged_accepted_bookings"],
            },
            status=status.HTTP_200_OK,
        )
