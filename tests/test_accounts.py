"""Tests for the custom user model."""

import pytest

pytestmark = pytest.mark.django_db


def test_avatar_url_falls_back_to_gravatar(user):
    url = user.get_avatar_url()
    assert 'gravatar.com/avatar/' in url


def test_full_name_or_username_uses_username_when_no_name(user):
    assert user.get_full_name_or_username() == 'alice'


def test_full_name_or_username_prefers_full_name(user):
    user.first_name = 'Alice'
    user.last_name = 'Smith'
    user.save()
    assert user.get_full_name_or_username() == 'Alice Smith'


def test_email_is_unique(user, django_user_model):
    with pytest.raises(Exception):
        django_user_model.objects.create_user(
            username='dupe',
            email='alice@example.com',
            password='x',
        )
