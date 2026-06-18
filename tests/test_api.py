"""Tests for the blog REST API."""

import pytest

pytestmark = pytest.mark.django_db


def test_post_list_returns_only_published(client, make_post):
    make_post(title='Public', status='published')
    make_post(title='Secret', status='draft')
    response = client.get('/api/posts/')
    assert response.status_code == 200
    titles = [item['title'] for item in response.json()['results']]
    assert 'Public' in titles
    assert 'Secret' not in titles


def test_post_detail_endpoint(client, post):
    response = client.get(f'/api/posts/{post.id}/')
    assert response.status_code == 200
    assert response.json()['slug'] == post.slug


def test_featured_endpoint(client, make_post):
    make_post(title='Featured one', is_featured=True)
    make_post(title='Plain one', is_featured=False)
    response = client.get('/api/posts/featured/')
    assert response.status_code == 200
    titles = [item['title'] for item in response.json()]
    assert titles == ['Featured one']


def test_popular_orders_by_views(client, make_post):
    low = make_post(title='Low')
    high = make_post(title='High')
    high.views_count = 50
    high.save(update_fields=['views_count'])
    response = client.get('/api/posts/popular/')
    assert response.status_code == 200
    titles = [item['title'] for item in response.json()]
    assert titles[0] == 'High'


def test_categories_endpoint(client, category):
    response = client.get('/api/categories/')
    assert response.status_code == 200
    names = [item['name'] for item in response.json()['results']]
    assert 'Python' in names
