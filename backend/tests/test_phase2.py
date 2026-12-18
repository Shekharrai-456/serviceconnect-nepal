"""Phase 2 tests: accounts, cookie JWT auth, email verification, password reset, and provider verification."""
import io
from decimal import Decimal
from PIL import Image
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import SingleUseToken, TokenPurpose, User, UserRole
from apps.bookings.models import Booking, BookingStatus, BookingStatusHistory
from apps.categories.models import Category
from apps.notifications.models import Notification
from apps.providers.models import DocumentType, Location, ProviderProfile, VerificationStatus
from apps.services.models import PricingType, Service, ServiceStatus


def _make_png_file(name="id.png") -> SimpleUploadedFile:
    buf = io.BytesIO()
    Image.new("RGB", (20, 20), color="blue").save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type="image/png")


@pytest.mark.django_db
def test_register_customer_provider_and_reject_admin_role():
    client = APIClient()

    # Public registration MUST NOT create admins
    bad_admin = client.post(
        "/api/v1/auth/register",
        {
            "name": "Evil Admin",
            "email": "evil@example.com",
            "phone": "9800000000",
            "password": "StrongPassword123!",
            "role": "admin",
        },
        format="json",
    )
    assert bad_admin.status_code == 400

    # Invalid Nepali mobile number
    bad_phone = client.post(
        "/api/v1/auth/register",
        {
            "name": "Bad Phone",
            "email": "badphone@example.com",
            "phone": "12345",
            "password": "StrongPassword123!",
            "role": "customer",
        },
        format="json",
    )
    assert bad_phone.status_code == 400

    # Valid customer registration
    cust_res = client.post(
        "/api/v1/auth/register",
        {
            "name": "Sita Sharma",
            "email": "sita@example.com",
            "phone": "9841000001",
            "password": "StrongPassword123!",
            "role": "customer",
        },
        format="json",
    )
    assert cust_res.status_code == 201
    assert cust_res.json()["user"]["role"] == "customer"
    assert User.objects.get(email="sita@example.com").customer_profile is not None
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_cookie_login_refresh_rotation_and_logout():
    User.objects.create_user(
        email="user@example.com",
        password="StrongPassword123!",
        name="Test User",
        phone="9841000002",
        role=UserRole.CUSTOMER,
    )
    client = APIClient(enforce_csrf_checks=True)

    login_res = client.post(
        "/api/v1/auth/login",
        {"email": "user@example.com", "password": "StrongPassword123!"},
        format="json",
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.cookies
    assert "refresh_token" in login_res.cookies
    assert login_res.cookies["access_token"]["httponly"] is True

    # GET profile via cookie
    prof_res = client.get("/api/v1/auth/profile")
    assert prof_res.status_code == 200
    assert prof_res.json()["email"] == "user@example.com"

    # PATCH profile requires CSRF when using cookie auth
    csrf_token = client.cookies["csrftoken"].value
    patch_no_csrf = client.patch(
        "/api/v1/auth/profile",
        {"name": "Updated Name"},
        format="json",
    )
    assert patch_no_csrf.status_code == 403

    patch_ok = client.patch(
        "/api/v1/auth/profile",
        {"name": "Updated Name", "default_address": "Kathmandu"},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_token,
    )
    assert patch_ok.status_code == 200
    assert patch_ok.json()["name"] == "Updated Name"
    assert patch_ok.json()["default_address"] == "Kathmandu"

    # Refresh rotates refresh_token
    old_refresh = client.cookies["refresh_token"].value
    refresh_res = client.post("/api/v1/auth/token/refresh", HTTP_X_CSRFTOKEN=csrf_token)
    assert refresh_res.status_code == 200
    assert refresh_res.cookies["refresh_token"].value != old_refresh

    # Logout clears cookies
    logout_res = client.post("/api/v1/auth/logout", HTTP_X_CSRFTOKEN=csrf_token)
    assert logout_res.status_code == 200
    assert logout_res.cookies["access_token"].value == ""


@pytest.mark.django_db
def test_email_verification_and_password_reset_single_use():
    client = APIClient()
    user = User.objects.create_user(
        email="reset@example.com",
        password="OldPassword123!",
        name="Reset User",
        phone="9841000003",
        role=UserRole.CUSTOMER,
    )

    verify_token = SingleUseToken.issue(user, TokenPurpose.EMAIL_VERIFY, ttl_minutes=60)
    res = client.post("/api/v1/auth/email/verify", {"token": verify_token.token}, format="json")
    assert res.status_code == 200
    user.refresh_from_db()
    assert user.email_verified is True

    # Single-use: reusing fails
    reuse = client.post("/api/v1/auth/email/verify", {"token": verify_token.token}, format="json")
    assert reuse.status_code == 400

    # Password reset
    req_res = client.post("/api/v1/auth/password/reset", {"email": "reset@example.com"}, format="json")
    assert req_res.status_code == 200
    reset_token = SingleUseToken.objects.filter(user=user, purpose=TokenPurpose.PASSWORD_RESET, used_at__isnull=True).first()
    assert reset_token is not None

    confirm_res = client.post(
        "/api/v1/auth/password/reset/confirm",
        {"token": reset_token.token, "new_password": "NewStrongPassword123!"},
        format="json",
    )
    assert confirm_res.status_code == 200

    # Reuse fails
    reuse_reset = client.post(
        "/api/v1/auth/password/reset/confirm",
        {"token": reset_token.token, "new_password": "AnotherPassword123!"},
        format="json",
    )
    assert reuse_reset.status_code == 400

    # Login with new password succeeds
    login_res = client.post(
        "/api/v1/auth/login",
        {"email": "reset@example.com", "password": "NewStrongPassword123!"},
        format="json",
    )
    assert login_res.status_code == 200


@pytest.mark.django_db
def test_provider_verification_lifecycle_privacy_and_suspension():
    client = APIClient()

    # Register provider
    reg = client.post(
        "/api/v1/auth/register",
        {
            "name": "Bikash Lama",
            "business_name": "Lama Repairs",
            "email": "bikash@example.com",
            "phone": "9851000001",
            "password": "StrongPassword123!",
            "role": "provider",
        },
        format="json",
    )
    assert reg.status_code == 201
    prov_user = User.objects.get(email="bikash@example.com")
    provider = prov_user.provider_profile

    # Authenticate as provider
    client.force_authenticate(user=prov_user)

    # Cannot submit before email verification (AUTH-3)
    submit_unverified = client.post("/api/v1/providers/me/submit")
    assert submit_unverified.status_code == 400

    prov_user.email_verified = True
    prov_user.save(update_fields=["email_verified"])

    # Cannot submit without identity document (PRO-2)
    submit_no_doc = client.post("/api/v1/providers/me/submit")
    assert submit_no_doc.status_code == 400

    # Invalid file content rejected
    bad_file = SimpleUploadedFile("fake.png", b"not-an-image", content_type="image/png")
    bad_upload = client.post(
        "/api/v1/providers/me/documents",
        {"type": DocumentType.CITIZENSHIP, "file": bad_file},
        format="multipart",
    )
    assert bad_upload.status_code == 400

    # Valid document upload
    good_upload = client.post(
        "/api/v1/providers/me/documents",
        {"type": DocumentType.CITIZENSHIP, "file": _make_png_file()},
        format="multipart",
    )
    assert good_upload.status_code == 201

    # Update profile with service areas and availability
    loc = Location.objects.first()
    patch_res = client.patch(
        "/api/v1/providers/me",
        {
            "description": "10 years in electrical & plumbing.",
            "experience_years": 10,
            "service_area_ids": [loc.id],
            "availabilities": [{"weekday": 0, "start_time": "09:00:00", "end_time": "17:00:00"}],
        },
        format="json",
    )
    assert patch_res.status_code == 200
    assert len(patch_res.json()["verification_documents"]) == 1

    # Submit for verification -> pending
    submit_ok = client.post("/api/v1/providers/me/submit")
    assert submit_ok.status_code == 200
    assert submit_ok.json()["verification_status"] == VerificationStatus.PENDING

    # Provider cannot approve themselves
    self_approve = client.post(f"/api/v1/admin/providers/{provider.pk}/approve")
    assert self_approve.status_code == 403

    # Admin rejects without reason -> 400; with reason -> rejected
    admin_user = User.objects.create_superuser(
        email="admin@example.com",
        password="AdminPassword123!",
        name="Platform Admin",
        phone="9800000099",
    )
    client.force_authenticate(user=admin_user)

    reject_no_reason = client.post(f"/api/v1/admin/providers/{provider.pk}/reject", {}, format="json")
    assert reject_no_reason.status_code == 400

    reject_ok = client.post(
        f"/api/v1/admin/providers/{provider.pk}/reject",
        {"reason": "Document photo is blurry."},
        format="json",
    )
    assert reject_ok.status_code == 200
    assert reject_ok.json()["verification_status"] == VerificationStatus.REJECTED

    # Provider resubmits -> pending, then Admin approves -> verified
    client.force_authenticate(user=prov_user)
    resubmit = client.post("/api/v1/providers/me/submit")
    assert resubmit.status_code == 200
    assert resubmit.json()["verification_status"] == VerificationStatus.PENDING

    client.force_authenticate(user=admin_user)
    approve_res = client.post(f"/api/v1/admin/providers/{provider.pk}/approve")
    assert approve_res.status_code == 200
    assert approve_res.json()["verification_status"] == VerificationStatus.VERIFIED
    assert Notification.objects.filter(user=prov_user, type="verification_approved").exists()

    # Public endpoint shows verified provider WITHOUT private verification_documents (PRO-5)
    anon = APIClient()
    pub_list = anon.get("/api/v1/providers/")
    assert pub_list.status_code == 200
    assert len(pub_list.json()["results"]) == 1
    assert "verification_documents" not in pub_list.json()["results"][0]

    # Suspension cascade (Section 7): hides active services, cancels pending bookings, flags accepted
    cust = User.objects.create_user(
        email="cust_susp@example.com",
        password="StrongPassword123!",
        name="Customer",
        phone="9841000099",
        role=UserRole.CUSTOMER,
    )
    cat = Category.objects.get(name="Electrical")
    svc = Service.objects.create(
        provider=provider,
        category=cat,
        title="Wiring",
        description="Home wiring",
        price=Decimal("1000.00"),
        pricing_type=PricingType.FIXED,
        status=ServiceStatus.ACTIVE,
    )
    pending_bkg = Booking.objects.create(
        customer=cust,
        provider=provider,
        service=svc,
        scheduled_at=timezone.now() + timezone.timedelta(days=1),
        address="Thamel",
        contact_phone="9841000099",
        description="Switchboard",
        price_snapshot=svc.price,
        pricing_type_snapshot=svc.pricing_type,
        status=BookingStatus.PENDING,
    )
    accepted_bkg = Booking.objects.create(
        customer=cust,
        provider=provider,
        service=svc,
        scheduled_at=timezone.now() + timezone.timedelta(days=2),
        address="Thamel",
        contact_phone="9841000099",
        description="Fan install",
        price_snapshot=svc.price,
        pricing_type_snapshot=svc.pricing_type,
        status=BookingStatus.ACCEPTED,
    )

    susp_res = client.post(f"/api/v1/admin/providers/{provider.pk}/suspend")
    assert susp_res.status_code == 200
    assert susp_res.json()["hidden_services"] == 1
    assert susp_res.json()["cancelled_pending_bookings"] == 1
    assert susp_res.json()["flagged_accepted_bookings"] == 1

    svc.refresh_from_db()
    pending_bkg.refresh_from_db()
    accepted_bkg.refresh_from_db()
    assert svc.status == ServiceStatus.HIDDEN
    assert pending_bkg.status == BookingStatus.CANCELLED
    assert accepted_bkg.flagged_for_review is True
    assert BookingStatusHistory.objects.filter(booking=pending_bkg, new_status=BookingStatus.CANCELLED).exists()
