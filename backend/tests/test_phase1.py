"""Phase 1 smoke and data-model tests."""
from decimal import Decimal
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.utils import timezone
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.bookings.models import Booking, BookingStatus, BookingStatusHistory
from apps.categories.models import Category
from apps.favorites.models import Favorite
from apps.providers.models import ProviderProfile, VerificationStatus
from apps.reviews.models import Review
from apps.services.models import PricingType, Service, ServiceStatus


@pytest.mark.django_db
def test_health_and_schema_endpoints():
    client = APIClient()
    health = client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    schema = client.get("/api/v1/schema/")
    assert schema.status_code == 200


@pytest.mark.django_db
def test_seed_categories_exist():
    names = set(Category.objects.values_list("name", flat=True))
    expected = {
        "Electrical",
        "Plumbing",
        "Cleaning",
        "Photography",
        "Vehicle Repair",
        "Carpentry",
    }
    assert expected.issubset(names)


@pytest.mark.django_db
def test_category_in_use_cannot_be_deleted():
    user = User.objects.create_user(
        email="prov@example.com",
        password="Password123!",
        name="Ram Thapa",
        phone="9800000001",
        role=UserRole.PROVIDER,
    )
    provider = ProviderProfile.objects.create(
        user=user,
        business_name="Thapa Electricals",
        verification_status=VerificationStatus.VERIFIED,
    )
    category = Category.objects.get(name="Electrical")
    Service.objects.create(
        provider=provider,
        category=category,
        title="House Wiring",
        description="Complete home wiring",
        price=Decimal("1500.00"),
        pricing_type=PricingType.STARTING_FROM,
        status=ServiceStatus.ACTIVE,
    )

    with pytest.raises(ProtectedError):
        category.delete()


@pytest.mark.django_db
def test_booking_history_review_and_favorite_constraints():
    customer = User.objects.create_user(
        email="cust@example.com",
        password="Password123!",
        name="Sita Rai",
        phone="9800000002",
        role=UserRole.CUSTOMER,
    )
    prov_user = User.objects.create_user(
        email="prov2@example.com",
        password="Password123!",
        name="Hari Gurung",
        phone="9800000003",
        role=UserRole.PROVIDER,
    )
    provider = ProviderProfile.objects.create(
        user=prov_user,
        business_name="Gurung Plumbing",
        verification_status=VerificationStatus.VERIFIED,
    )
    category = Category.objects.get(name="Plumbing")
    service = Service.objects.create(
        provider=provider,
        category=category,
        title="Pipe Leak Fix",
        description="Fix leaking pipes",
        price=Decimal("800.00"),
        pricing_type=PricingType.FIXED,
        status=ServiceStatus.ACTIVE,
    )

    booking = Booking.objects.create(
        customer=customer,
        provider=service.provider,
        service=service,
        scheduled_at=timezone.now() + timezone.timedelta(days=1),
        address="Lalitpur-3, Pulchowk",
        contact_phone="9800000002",
        description="Kitchen sink leak",
        price_snapshot=service.price,
        pricing_type_snapshot=service.pricing_type,
        status=BookingStatus.COMPLETED,
    )
    history = BookingStatusHistory.objects.create(
        booking=booking,
        old_status="",
        new_status=BookingStatus.PENDING,
        changed_by=customer,
        reason="Initial booking",
    )
    assert history.pk is not None

    Review.objects.create(booking=booking, rating=5, comment="Fast and clean work.")
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Review.objects.create(booking=booking, rating=4)

    Favorite.objects.create(customer=customer, provider=provider)
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Favorite.objects.create(customer=customer, provider=provider)
