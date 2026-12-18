"""File validation and private document storage helpers."""
import io
import os
import uuid
from pathlib import Path
from PIL import Image, UnidentifiedImageError
import cloudinary
import cloudinary.uploader
from django.conf import settings
from rest_framework import serializers


ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_upload_file(uploaded_file) -> str:
    """Validate file size (<=5MB) and actual content (JPEG/PNG/WebP/PDF). Returns extension."""
    if not uploaded_file:
        raise serializers.ValidationError("A file is required.")

    if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
        raise serializers.ValidationError("File size must not exceed 5 MB.")

    raw_bytes = uploaded_file.read()
    uploaded_file.seek(0)

    if raw_bytes.startswith(b"%PDF-"):
        return "pdf"

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
            fmt = (img.format or "").upper()
    except (UnidentifiedImageError, OSError, ValueError):
        fmt = ""

    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise serializers.ValidationError(
            "Unsupported or invalid file content. Allowed formats: JPEG, PNG, WebP, PDF."
        )
    return "jpg" if fmt == "JPEG" else fmt.lower()


def upload_private_document(uploaded_file, provider_id: int, ext: str) -> str:
    """Store verification document privately (Cloudinary authenticated or local private dir)."""
    cloud_name = os.environ.get("CLOUDINARY_CLOUD_NAME", "").strip()
    api_key = os.environ.get("CLOUDINARY_API_KEY", "").strip()
    api_secret = os.environ.get("CLOUDINARY_API_SECRET", "").strip()

    if cloud_name and api_key and api_secret:
        cloudinary.config(cloud_name=cloud_name, api_key=api_key, api_secret=api_secret)
        result = cloudinary.uploader.upload(
            uploaded_file,
            folder=f"serviceconnect/verification/{provider_id}",
            type="authenticated",
            resource_type="auto",
        )
        return result["public_id"]

    private_dir = Path(settings.BASE_DIR) / "private_media" / "verification" / str(provider_id)
    private_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{ext}"
    dest = private_dir / filename
    with open(dest, "wb") as f:
        for chunk in uploaded_file.chunks():
            f.write(chunk)
    return f"private://verification/{provider_id}/{filename}"
