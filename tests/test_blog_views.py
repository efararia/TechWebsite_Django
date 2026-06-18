"""Tests for blog views."""

import pytest
from django.urls import reverse

from apps.blog.models import Bookmark, Newsletter

pytestmark = pytest.mark.django_db


def test_home_lists_published_posts(client, make_post):
    make_post(title='Visible', status='published')
    make_post(title='Hidden', status='draft')
    response = client.get(reverse('blog:home'))
    assert response.status_code == 200
    assert b'Visible' in response.content
    assert b'Hidden' not in response.content


def test_post_detail_increments_views(client, post):
    response = client.get(post.get_absolute_url())
    assert response.status_code == 200
    post.refresh_from_db()
    assert post.views_count == 1


def test_draft_detail_returns_404(client, make_post):
    draft = make_post(status='draft')
    response = client.get(draft.get_absolute_url())
    assert response.status_code == 404


def test_category_detail(client, post, category):
    response = client.get(
        reverse('blog:category_detail', kwargs={'slug': category.slug})
    )
    assert response.status_code == 200


def test_search_finds_matching_post(client, make_post):
    make_post(title='Django Tips', status='published')
    response = client.get(reverse('blog:search'), {'q': 'Django'})
    assert response.status_code == 200
    assert b'Django Tips' in response.content


def test_bookmark_requires_login(client, post):
    response = client.get(reverse('blog:bookmark_post', kwargs={'slug': post.slug}))
    assert response.status_code == 302
    assert '/login' in response.url or 'accounts' in response.url


def test_bookmark_toggle(client, post, user):
    client.force_login(user)
    url = reverse('blog:bookmark_post', kwargs={'slug': post.slug})

    client.get(url)
    assert Bookmark.objects.filter(user=user, post=post).exists()

    client.get(url)
    assert not Bookmark.objects.filter(user=user, post=post).exists()


def test_newsletter_subscribe_creates_subscription(client):
    response = client.post(
        reverse('blog:newsletter_subscribe'),
        {'email': 'new@example.com'},
    )
    assert response.status_code == 302
    assert Newsletter.objects.filter(email='new@example.com').exists()
