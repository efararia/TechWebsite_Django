"""Tests for comment models."""

import pytest

from apps.comments.models import Comment

pytestmark = pytest.mark.django_db


def test_comment_str(post, user):
    comment = Comment.objects.create(post=post, user=user, content='Nice post')
    assert str(comment) == f'{user.username} on {post.title}'


def test_replies_count(post, user, other_user):
    parent = Comment.objects.create(post=post, user=user, content='Parent')
    Comment.objects.create(post=post, user=other_user, content='Reply', parent=parent)
    parent.refresh_from_db()
    assert parent.get_replies_count() == 1


def test_comment_defaults_to_unapproved(post, user):
    comment = Comment.objects.create(post=post, user=user, content='Pending')
    assert comment.is_approved is False
