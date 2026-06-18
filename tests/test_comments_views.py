"""Tests for comment views."""

import pytest
from django.urls import reverse

from apps.comments.models import Comment, CommentLike, CommentReport

pytestmark = pytest.mark.django_db


def test_add_comment_requires_login(client, post):
    response = client.post(
        reverse('comments:add_comment', kwargs={'post_slug': post.slug}),
        {'content': 'Hi'},
    )
    assert response.status_code == 302
    assert Comment.objects.count() == 0


def test_regular_user_comment_is_unapproved(client, post, user):
    client.force_login(user)
    client.post(
        reverse('comments:add_comment', kwargs={'post_slug': post.slug}),
        {'content': 'Needs moderation'},
    )
    comment = Comment.objects.get()
    assert comment.is_approved is False
    assert comment.user == user


def test_staff_comment_is_auto_approved(client, post, django_user_model):
    staff = django_user_model.objects.create_user(
        username='mod', email='mod@example.com', password='x', is_staff=True
    )
    client.force_login(staff)
    client.post(
        reverse('comments:add_comment', kwargs={'post_slug': post.slug}),
        {'content': 'Approved on the spot'},
    )
    assert Comment.objects.get().is_approved is True


def test_comment_blocked_when_disabled(client, make_post, user):
    post = make_post(allow_comments=False)
    client.force_login(user)
    client.post(
        reverse('comments:add_comment', kwargs={'post_slug': post.slug}),
        {'content': 'Nope'},
    )
    assert Comment.objects.count() == 0


def test_vote_comment_like_then_toggle_off(client, post, user, other_user):
    comment = Comment.objects.create(post=post, user=other_user, content='x', is_approved=True)
    client.force_login(user)
    url = reverse('comments:vote_comment', kwargs={'comment_id': comment.id})

    response = client.post(url, {'vote_type': 'like'})
    assert response.status_code == 200
    assert response.json()['likes_count'] == 1

    client.post(url, {'vote_type': 'like'})
    assert CommentLike.objects.filter(comment=comment).count() == 0


def test_report_comment_once(client, post, user, other_user):
    comment = Comment.objects.create(post=post, user=other_user, content='x', is_approved=True)
    client.force_login(user)
    url = reverse('comments:report_comment', kwargs={'comment_id': comment.id})

    client.post(url, {'reason': 'spam', 'description': 'looks like spam'})
    assert CommentReport.objects.filter(comment=comment, reported_by=user).count() == 1

    # A second report by the same user must not create a duplicate
    client.post(url, {'reason': 'spam', 'description': 'again'})
    assert CommentReport.objects.filter(comment=comment, reported_by=user).count() == 1
