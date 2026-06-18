"""Shared pytest fixtures."""

import pytest
from django.contrib.auth import get_user_model

from apps.blog.models import Category, Post

User = get_user_model()


@pytest.fixture(autouse=True)
def _disable_debug_toolbar(settings):
    """Keep django-debug-toolbar out of rendered responses during tests."""
    settings.DEBUG_TOOLBAR_CONFIG = {'SHOW_TOOLBAR_CALLBACK': lambda request: False}


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username='alice',
        email='alice@example.com',
        password='testpass123',
    )


@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        username='bob',
        email='bob@example.com',
        password='testpass123',
    )


@pytest.fixture
def category(db):
    return Category.objects.create(name='Python', description='Python posts')


@pytest.fixture
def make_post(db, user, category):
    """Factory to build posts with sensible defaults."""
    def _make(**kwargs):
        defaults = {
            'title': 'Hello World',
            'author': user,
            'category': category,
            'excerpt': 'A short intro.',
            'content': 'word ' * 400,
            'status': 'published',
        }
        defaults.update(kwargs)
        return Post.objects.create(**defaults)
    return _make


@pytest.fixture
def post(make_post):
    return make_post()
