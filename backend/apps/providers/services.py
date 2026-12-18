"""Business logic for provider verification and admin moderation."""
from django.db import transaction
from rest_framework.exceptions import ValidationError
from apps.bookings.models import Booking, BookingStatus, BookingStatusHistory
from apps.notifications.models import Notification
from apps.providers.models import DocumentType, ProviderProfile, VerificationStatus
from apps.services.models import Service, ServiceStatus


IDENTITY_DOC_TYPES = {
    DocumentType.CITIZENSHIP,
    DocumentType.NATIONAL_ID,
    DocumentType.PASSPORT,
    DocumentType.DRIVING_LICENCE,
}


def submit_provider_for_verification(provider: ProviderProfile) -> ProviderProfile:
    """Transition provider from draft/rejected -> pending if eligible."""
    if not provider.user.email_verified:
        raise ValidationError("Verify your email address before submitting for verification.")

    if provider.verification_status not in (VerificationStatus.DRAFT, VerificationStatus.REJECTED):
        raise ValidationError(
            f"Cannot submit verification from status '{provider.verification_status}'."
        )

    has_identity_doc = provider.verification_documents.filter(
        type__in=IDENTITY_DOC_TYPES
    ).exists()
    if not has_identity_doc:
        raise ValidationError(
            "Upload at least one identity document (citizenship, national ID, passport, or driving licence) before submitting."
        )

    provider.verification_status = VerificationStatus.PENDING
    provider.rejection_reason = ""
    provider.save(update_fields=["verification_status", "rejection_reason", "updated_at"])
    return provider


@transaction.atomic
def approve_provider(provider: ProviderProfile) -> ProviderProfile:
    """Transition provider from pending -> verified and notify them."""
    provider = ProviderProfile.objects.select_for_update().get(pk=provider.pk)
    if provider.verification_status != VerificationStatus.PENDING:
        raise ValidationError(
            f"Only pending providers can be approved (current: '{provider.verification_status}')."
        )

    provider.verification_status = VerificationStatus.VERIFIED
    provider.rejection_reason = ""
    provider.save(update_fields=["verification_status", "rejection_reason", "updated_at"])

    Notification.objects.create(
        user=provider.user,
        type="verification_approved",
        message="Your provider profile has been verified. You can now publish services.",
        related_object=f"provider:{provider.pk}",
    )
    return provider


@transaction.atomic
def reject_provider(provider: ProviderProfile, reason: str) -> ProviderProfile:
    """Transition provider from pending -> rejected with a required reason."""
    provider = ProviderProfile.objects.select_for_update().get(pk=provider.pk)
    if provider.verification_status != VerificationStatus.PENDING:
        raise ValidationError(
            f"Only pending providers can be rejected (current: '{provider.verification_status}')."
        )

    provider.verification_status = VerificationStatus.REJECTED
    provider.rejection_reason = reason
    provider.save(update_fields=["verification_status", "rejection_reason", "updated_at"])

    Notification.objects.create(
        user=provider.user,
        type="verification_rejected",
        message=f"Your verification was rejected: {reason}",
        related_object=f"provider:{provider.pk}",
    )
    return provider


@transaction.atomic
def suspend_provider(provider: ProviderProfile, admin_user) -> dict:
    """Suspend a verified provider, hide services, cancel pending bookings, and flag accepted jobs."""
    provider = ProviderProfile.objects.select_for_update().get(pk=provider.pk)
    if provider.verification_status != VerificationStatus.VERIFIED:
        raise ValidationError(
            f"Only verified providers can be suspended (current: '{provider.verification_status}')."
        )

    provider.verification_status = VerificationStatus.SUSPENDED
    provider.save(update_fields=["verification_status", "updated_at"])

    hidden_services_count = Service.objects.filter(
        provider=provider, status=ServiceStatus.ACTIVE
    ).update(status=ServiceStatus.HIDDEN)

    pending_bookings = list(
        Booking.objects.select_for_update().filter(
            provider=provider, status=BookingStatus.PENDING
        )
    )
    for booking in pending_bookings:
        booking.status = BookingStatus.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        BookingStatusHistory.objects.create(
            booking=booking,
            old_status=BookingStatus.PENDING,
            new_status=BookingStatus.CANCELLED,
            changed_by=admin_user,
            reason="Provider suspended by admin.",
        )
        Notification.objects.create(
            user=booking.customer,
            type="booking_cancelled",
            message=f"Your pending booking #{booking.pk} was cancelled because the provider was suspended.",
            related_object=f"booking:{booking.pk}",
        )

    flagged_accepted_count = Booking.objects.filter(
        provider=provider, status=BookingStatus.ACCEPTED
    ).update(flagged_for_review=True)

    Notification.objects.create(
        user=provider.user,
        type="verification_suspended",
        message="Your provider account has been suspended by an administrator.",
        related_object=f"provider:{provider.pk}",
    )

    return {
        "provider": provider,
        "hidden_services": hidden_services_count,
        "cancelled_pending_bookings": len(pending_bookings),
        "flagged_accepted_bookings": flagged_accepted_count,
    }
