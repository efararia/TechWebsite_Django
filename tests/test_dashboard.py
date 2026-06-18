"""Tests for the dashboard and its moderation endpoints."""

import pytest
from django.urls import reverse

from apps.comments.models import Comment, CommentReport

pytestmark = pytest.mark.django_db


@pytest.fixture
def staff(django_user_model):
    return django_user_model.objects.create_user(
        username='staff', email='staff@example.com', password='x', is_staff=True
    )


@pytest.fixture
def pending_comment(post, user):
    return Comment.objects.create(post=post, user=user, content='Pending', is_approved=False)


def test_dashboard_requires_staff(client, user):
    client.force_login(user)
    response = client.get(reverse('dashboard:home'))
    # staff_member_required redirects non-staff to the admin login
    assert response.status_code == 302


def test_dashboard_home_renders_for_staff(client, staff):
    client.force_login(staff)
    response = client.get(reverse('dashboard:home'))
    assert response.status_code == 200


def test_analytics_page_renders(client, staff):
    client.force_login(staff)
    response = client.get(reverse('dashboard:analytics'))
    assert response.status_code == 200


def test_moderate_page_renders(client, staff):
    client.force_login(staff)
    response = client.get(reverse('dashboard:moderate_comments'))
    assert response.status_code == 200


def test_approve_comment(client, staff, pending_comment):
    client.force_login(staff)
    response = client.post(
        reverse('dashboard:approve_comment', kwargs={'comment_id': pending_comment.id})
    )
    assert response.status_code == 302
    pending_comment.refresh_from_db()
    assert pending_comment.is_approved is True
    assert pending_comment.is_spam is False


def test_mark_comment_spam(client, staff, pending_comment):
    client.force_login(staff)
    client.post(reverse('dashboard:mark_comment_spam', kwargs={'comment_id': pending_comment.id}))
    pending_comment.refresh_from_db()
    assert pending_comment.is_spam is True
    assert pending_comment.is_approved is False


def test_delete_comment(client, staff, pending_comment):
    client.force_login(staff)
    client.post(reverse('dashboard:delete_comment', kwargs={'comment_id': pending_comment.id}))
    assert not Comment.objects.filter(id=pending_comment.id).exists()


def test_moderation_actions_reject_get(client, staff, pending_comment):
    client.force_login(staff)
    response = client.get(
        reverse('dashboard:approve_comment', kwargs={'comment_id': pending_comment.id})
    )
    assert response.status_code == 405


def test_review_report(client, staff, pending_comment, other_user):
    report = CommentReport.objects.create(
        comment=pending_comment, reported_by=other_user, reason='spam'
    )
    client.force_login(staff)
    client.post(reverse('dashboard:review_report', kwargs={'report_id': report.id}))
    report.refresh_from_db()
    assert report.is_reviewed is True
    assert report.reviewed_by == staff
