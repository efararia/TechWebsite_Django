"""
Celery tasks for blog app
"""

from celery import shared_task
from django.core.mail import send_mass_mail
from django.utils import timezone
from django.template.loader import render_to_string
from .models import Post, Newsletter


@shared_task
def publish_scheduled_posts():
    """
    Publish posts that are scheduled for now or earlier
    """
    now = timezone.now()
    scheduled_posts = Post.objects.filter(
        status='scheduled',
        scheduled_at__lte=now
    )
    
    count = 0
    for post in scheduled_posts:
        post.status = 'published'
        post.published_at = now
        post.save()
        count += 1
    
    return f"Published {count} scheduled posts"


@shared_task
def send_weekly_newsletter():
    """
    Send weekly newsletter with latest posts
    """
    # Get active newsletter subscribers
    subscribers = Newsletter.objects.filter(is_active=True)
    
    if not subscribers.exists():
        return "No active subscribers"
    
    # Get last week's posts
    one_week_ago = timezone.now() - timezone.timedelta(days=7)
    recent_posts = Post.objects.filter(
        status='published',
        published_at__gte=one_week_ago
    ).order_by('-published_at')[:5]
    
    if not recent_posts.exists():
        return "No recent posts to send"
    
    # Prepare email content
    subject = "Tech Blog Weekly - Latest Posts"
    from_email = 'noreply@techblog.com'
    
    messages = []
    for subscriber in subscribers:
        html_content = render_to_string('blog/email/newsletter.html', {
            'posts': recent_posts,
            'subscriber_email': subscriber.email
        })
        
        messages.append((
            subject,
            html_content,
            from_email,
            [subscriber.email]
        ))
    
    # Send mass email
    send_mass_mail(messages, fail_silently=False)
    
    return f"Sent newsletter to {len(messages)} subscribers"


@shared_task
def send_new_post_notification(post_id):
    """
    Send notification email when new post is published
    """
    try:
        post = Post.objects.get(id=post_id, status='published')
    except Post.DoesNotExist:
        return "Post not found or not published"
    
    # Get subscribers who want email notifications
    from apps.accounts.models import User
    subscribers = User.objects.filter(
        email_notifications=True,
        newsletter_subscription=True
    )
    
    if not subscribers.exists():
        return "No subscribers with notifications enabled"
    
    subject = f"New Post: {post.title}"
    from_email = 'noreply@techblog.com'
    
    messages = []
    for user in subscribers:
        html_content = render_to_string('blog/email/new_post.html', {
            'post': post,
            'user': user
        })
        
        messages.append((
            subject,
            html_content,
            from_email,
            [user.email]
        ))
    
    send_mass_mail(messages, fail_silently=False)
    
    return f"Sent new post notification to {len(messages)} users"
