"""Validation shared by Admin image-upload forms."""

from PIL import Image, UnidentifiedImageError
from django.core.exceptions import ValidationError


MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image_upload(upload):
    """Allow small, verified JPEG, PNG, and WebP files only."""
    if upload.size > MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError("Image must be 5 MB or smaller.")
    try:
        image = Image.open(upload)
        image.verify()
        if image.format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError("Use a JPEG, PNG, or WebP image.")
    except (UnidentifiedImageError, OSError) as error:
        raise ValidationError("Upload a valid image file.") from error
    finally:
        upload.seek(0)
