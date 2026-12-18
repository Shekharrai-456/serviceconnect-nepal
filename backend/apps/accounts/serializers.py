"""Serializers for account registration, auth, verification, and profile."""
import re
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from apps.accounts.models import CustomerProfile, User, UserRole
from apps.providers.models import ProviderProfile, VerificationStatus


NEPALI_MOBILE_RE = re.compile(r"^(?:\+977)?9[678]\d{8}$")


def validate_nepali_phone(value: str) -> str:
    cleaned = re.sub(r"[\s\-()]", "", value.strip())
    if not NEPALI_MOBILE_RE.match(cleaned):
        raise serializers.ValidationError(
            "Enter a valid Nepali mobile number (e.g. 98XXXXXXXX or +97798XXXXXXXX)."
        )
    return cleaned


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20, validators=[validate_nepali_phone])
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(
        choices=[UserRole.CUSTOMER, UserRole.PROVIDER],
        default=UserRole.CUSTOMER,
    )
    business_name = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    @transaction.atomic
    def create(self, validated_data):
        business_name = validated_data.pop("business_name", "").strip()
        role = validated_data["role"]
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            name=validated_data["name"].strip(),
            phone=validated_data["phone"],
            role=role,
        )
        if role == UserRole.CUSTOMER:
            CustomerProfile.objects.create(user=user)
        elif role == UserRole.PROVIDER:
            ProviderProfile.objects.create(
                user=user,
                business_name=business_name or user.name,
                verification_status=VerificationStatus.DRAFT,
            )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].strip().lower()
        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=attrs["password"],
        )
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        attrs["user"] = user
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    default_address = serializers.CharField(required=False, allow_blank=True)
    photo = serializers.URLField(required=False, allow_blank=True)
    verification_status = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "name",
            "email",
            "phone",
            "role",
            "email_verified",
            "default_address",
            "photo",
            "verification_status",
            "created_at",
        ]
        read_only_fields = ["id", "email", "role", "email_verified", "verification_status", "created_at"]

    def validate_phone(self, value: str) -> str:
        return validate_nepali_phone(value)

    def get_verification_status(self, obj):
        if obj.role == UserRole.PROVIDER and hasattr(obj, "provider_profile"):
            return obj.provider_profile.verification_status
        return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.role == UserRole.CUSTOMER and hasattr(instance, "customer_profile"):
            data["default_address"] = instance.customer_profile.default_address
            data["photo"] = instance.customer_profile.photo
        elif instance.role == UserRole.PROVIDER and hasattr(instance, "provider_profile"):
            data["photo"] = instance.provider_profile.photo
            data["default_address"] = ""
        else:
            data["default_address"] = ""
            data["photo"] = ""
        return data

    def update(self, instance, validated_data):
        default_address = validated_data.pop("default_address", None)
        photo = validated_data.pop("photo", None)
        instance = super().update(instance, validated_data)
        if instance.role == UserRole.CUSTOMER:
            profile, _ = CustomerProfile.objects.get_or_create(user=instance)
            update_fields = []
            if default_address is not None:
                profile.default_address = default_address
                update_fields.append("default_address")
            if photo is not None:
                profile.photo = photo
                update_fields.append("photo")
            if update_fields:
                profile.save(update_fields=update_fields + ["updated_at"])
        return instance


class EmailVerifySerializer(serializers.Serializer):
    token = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value
