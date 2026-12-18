"""Serializers for providers, locations, availabilities, and verification."""
from django.db import transaction
from rest_framework import serializers
from apps.accounts.serializers import validate_nepali_phone
from apps.providers.models import (
    Availability,
    DocumentType,
    Location,
    ProviderProfile,
    ProviderServiceArea,
    VerificationDocument,
)


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "province", "district", "municipality", "area"]


class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = ["id", "weekday", "start_time", "end_time"]

    def validate_weekday(self, value: int) -> int:
        if value < 0 or value > 6:
            raise serializers.ValidationError("Weekday must be between 0 (Monday) and 6 (Sunday).")
        return value

    def validate(self, attrs):
        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError("end_time must be after start_time.")
        return attrs


class VerificationDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = VerificationDocument
        fields = ["id", "type", "private_file_ref", "uploaded_at"]
        read_only_fields = ["id", "private_file_ref", "uploaded_at"]


class VerificationDocumentUploadSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=DocumentType.choices)
    file = serializers.FileField()


class ProviderPublicSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="user.name", read_only=True)
    service_areas = serializers.SerializerMethodField()
    availabilities = AvailabilitySerializer(many=True, read_only=True)

    class Meta:
        model = ProviderProfile
        fields = [
            "id",
            "name",
            "business_name",
            "description",
            "experience_years",
            "photo",
            "verification_status",
            "service_areas",
            "availabilities",
            "created_at",
        ]

    def get_service_areas(self, obj):
        locations = [area.location for area in obj.service_areas.select_related("location").all()]
        return LocationSerializer(locations, many=True).data


class ProviderMeSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="user.name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    email_verified = serializers.BooleanField(source="user.email_verified", read_only=True)
    phone = serializers.CharField(source="user.phone", required=False)
    service_areas = serializers.SerializerMethodField()
    service_area_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
    )
    availabilities = AvailabilitySerializer(many=True, required=False)
    verification_documents = VerificationDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = ProviderProfile
        fields = [
            "id",
            "name",
            "email",
            "email_verified",
            "phone",
            "business_name",
            "description",
            "experience_years",
            "photo",
            "verification_status",
            "rejection_reason",
            "service_areas",
            "service_area_ids",
            "availabilities",
            "verification_documents",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "verification_status", "rejection_reason", "created_at", "updated_at"]

    def validate_phone(self, value: str) -> str:
        return validate_nepali_phone(value)

    def get_service_areas(self, obj):
        locations = [area.location for area in obj.service_areas.select_related("location").all()]
        return LocationSerializer(locations, many=True).data

    @transaction.atomic
    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        service_area_ids = validated_data.pop("service_area_ids", None)
        availabilities_data = validated_data.pop("availabilities", None)

        if "phone" in user_data:
            instance.user.phone = user_data["phone"]
            instance.user.save(update_fields=["phone", "updated_at"])

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if service_area_ids is not None:
            locations = list(Location.objects.filter(id__in=service_area_ids))
            if len(locations) != len(set(service_area_ids)):
                raise serializers.ValidationError({"service_area_ids": "One or more location IDs are invalid."})
            instance.service_areas.all().delete()
            ProviderServiceArea.objects.bulk_create(
                [ProviderServiceArea(provider=instance, location=loc) for loc in locations]
            )

        if availabilities_data is not None:
            instance.availabilities.all().delete()
            Availability.objects.bulk_create(
                [Availability(provider=instance, **item) for item in availabilities_data]
            )

        return instance


class AdminProviderSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    name = serializers.CharField(source="user.name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    service_areas = serializers.SerializerMethodField()
    availabilities = AvailabilitySerializer(many=True, read_only=True)
    verification_documents = VerificationDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = ProviderProfile
        fields = [
            "id",
            "user_id",
            "name",
            "email",
            "phone",
            "business_name",
            "description",
            "experience_years",
            "photo",
            "verification_status",
            "rejection_reason",
            "service_areas",
            "availabilities",
            "verification_documents",
            "created_at",
            "updated_at",
        ]

    def get_service_areas(self, obj):
        locations = [area.location for area in obj.service_areas.select_related("location").all()]
        return LocationSerializer(locations, many=True).data


class AdminRejectSerializer(serializers.Serializer):
    reason = serializers.CharField(min_length=3, max_length=1000)

    def validate_reason(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("A rejection reason is required.")
        return cleaned
