"""Tests for shared utilities in apps.core."""

import pytest
from django.core.exceptions import ValidationError

from apps.blog.models import Post
from apps.core.utils import (
    calculate_reading_time,
    generate_gravatar_url,
    generate_unique_slug,
    get_client_ip,
    validate_image_size,
)


def test_calculate_reading_time_minimum_one_minute():
    assert calculate_reading_time('a few words') == 1


def test_calculate_reading_time_scales_with_word_count():
    # 600 words at 200 wpm -> 3 minutes
    assert calculate_reading_time('word ' * 600) == 3


def test_calculate_reading_time_strips_html():
    assert calculate_reading_time('<p>hello</p>') == 1


def test_generate_gravatar_url_is_stable_for_same_email():
    first = generate_gravatar_url('USER@example.com')
    second = generate_gravatar_url('user@example.com')
    assert first == second
    assert 'gravatar.com/avatar/' in first


@pytest.mark.django_db
def test_generate_unique_slug_appends_suffix_on_collision(post):
    # `post` already owns the slug "hello-world"
    new_slug = generate_unique_slug(Post, 'Hello World')
    assert new_slug == 'hello-world-1'


class _FakeUpload:
    def __init__(self, size):
        self.size = size


def test_validate_image_size_accepts_small_file():
    assert validate_image_size(_FakeUpload(1024)) is True


def test_validate_image_size_rejects_large_file():
    with pytest.raises(ValidationError):
        validate_image_size(_FakeUpload(6 * 1024 * 1024))


class _FakeRequest:
    def __init__(self, meta):
        self.META = meta


def test_get_client_ip_prefers_forwarded_header():
    request = _FakeRequest({
        'HTTP_X_FORWARDED_FOR': '203.0.113.5, 70.41.3.18',
        'REMOTE_ADDR': '127.0.0.1',
    })
    assert get_client_ip(request) == '203.0.113.5'


def test_get_client_ip_falls_back_to_remote_addr():
    request = _FakeRequest({'REMOTE_ADDR': '127.0.0.1'})
    assert get_client_ip(request) == '127.0.0.1'
