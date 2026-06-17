"""
Core utilities - Helper functions
"""

import hashlib
import re
from django.utils.text import slugify as django_slugify
from django.core.exceptions import ValidationError


def generate_unique_slug(model_class, title, instance=None):
    """
    Generate a unique slug for a model instance
    """
    slug = django_slugify(title)
    unique_slug = slug
    num = 1
    
    while model_class.objects.filter(slug=unique_slug).exclude(pk=instance.pk if instance else None).exists():
        unique_slug = f"{slug}-{num}"
        num += 1
    
    return unique_slug


def calculate_reading_time(content):
    """
    Calculate estimated reading time in minutes
    Average reading speed: 200 words per minute
    """
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', content)
    
    # Count words
    word_count = len(text.split())
    
    # Calculate reading time (minimum 1 minute)
    reading_time = max(1, round(word_count / 200))
    
    return reading_time


def generate_gravatar_url(email, size=200):
    """
    Generate Gravatar URL from email
    """
    email_hash = hashlib.md5(email.lower().encode('utf-8')).hexdigest()
    return f"https://www.gravatar.com/avatar/{email_hash}?s={size}&d=identicon"


def validate_image_size(image, max_size_mb=5):
    """
    Validate uploaded image size
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    if image.size > max_size_bytes:
        raise ValidationError(f'Image size should not exceed {max_size_mb}MB')
    return True


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
