"""
Dashboard views - Admin analytics and management
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from datetime import timedelta
from apps.blog.models import Post, Category, PostView, Newsletter
from apps.comments.models import Comment, CommentReport
from apps.accounts.models import User


@staff_member_required
def dashboard_home(request):
    """Main dashboard view with analytics"""
    
    # Date ranges
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Total counts
    total_posts = Post.objects.count()
    published_posts = Post.objects.filter(status='published').count()
    draft_posts = Post.objects.filter(status='draft').count()
    total_users = User.objects.count()
    total_comments = Comment.objects.count()
    pending_comments = Comment.objects.filter(is_approved=False).count()
    total_categories = Category.objects.count()
    newsletter_subscribers = Newsletter.objects.filter(is_active=True).count()
    
    # Recent activity
    posts_this_week = Post.objects.filter(created_at__gte=week_ago).count()
    comments_this_week = Comment.objects.filter(created_at__gte=week_ago).count()
    users_this_week = User.objects.filter(date_joined__gte=week_ago).count()
    
    # Popular posts
    popular_posts = Post.objects.filter(
        status='published'
    ).order_by('-views_count')[:10]
    
    # Recent posts
    recent_posts = Post.objects.all().order_by('-created_at')[:5]
    
    # Recent comments (pending moderation)
    recent_comments = Comment.objects.filter(
        is_approved=False
    ).select_related('user', 'post').order_by('-created_at')[:10]
    
    # Comment reports
    pending_reports = CommentReport.objects.filter(
        is_reviewed=False
    ).select_related('comment', 'reported_by').order_by('-created_at')[:10]
    
    # Category stats
    category_stats = Category.objects.annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    ).order_by('-post_count')[:5]
    
    # Views data for chart (last 30 days)
    views_data = []
    for i in range(30, -1, -1):
        date = today - timedelta(days=i)
        views = PostView.objects.filter(viewed_at__date=date).count()
        views_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'views': views
        })
    
    context = {
        # Totals
        'total_posts': total_posts,
        'published_posts': published_posts,
        'draft_posts': draft_posts,
        'total_users': total_users,
        'total_comments': total_comments,
        'pending_comments': pending_comments,
        'total_categories': total_categories,
        'newsletter_subscribers': newsletter_subscribers,
        
        # Recent activity
        'posts_this_week': posts_this_week,
        'comments_this_week': comments_this_week,
        'users_this_week': users_this_week,
        
        # Lists
        'popular_posts': popular_posts,
        'recent_posts': recent_posts,
        'recent_comments': recent_comments,
        'pending_reports': pending_reports,
        'category_stats': category_stats,
        
        # Chart data
        'views_data': views_data,
    }
    
    return render(request, 'dashboard/home.html', context)


@staff_member_required
def moderate_comments(request):
    """Comment moderation panel"""
    
    pending_comments = Comment.objects.filter(
        is_approved=False,
        is_spam=False
    ).select_related('user', 'post').order_by('-created_at')
    
    spam_comments = Comment.objects.filter(
        is_spam=True
    ).select_related('user', 'post').order_by('-created_at')[:50]
    
    context = {
        'pending_comments': pending_comments,
        'spam_comments': spam_comments,
    }
    
    return render(request, 'dashboard/moderate_comments.html', context)


@staff_member_required
def analytics_view(request):
    """Detailed analytics view"""
    
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Top authors
    top_authors = User.objects.annotate(
        post_count=Count('posts', filter=Q(posts__status='published'))
    ).filter(post_count__gt=0).order_by('-post_count')[:10]
    
    # Most commented posts
    most_commented = Post.objects.filter(
        status='published'
    ).annotate(
        comment_count=Count('comments', filter=Q(comments__is_approved=True))
    ).order_by('-comment_count')[:10]
    
    # Most active commenters
    active_commenters = User.objects.annotate(
        comment_count=Count('comments', filter=Q(comments__is_approved=True))
    ).filter(comment_count__gt=0).order_by('-comment_count')[:10]
    
    context = {
        'top_authors': top_authors,
        'most_commented': most_commented,
        'active_commenters': active_commenters,
    }

    return render(request, 'dashboard/analytics.html', context)


@staff_member_required
@require_POST
def approve_comment(request, comment_id):
    """Approve a pending comment."""
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_approved = True
    comment.is_spam = False
    comment.save(update_fields=['is_approved', 'is_spam', 'updated_at'])
    messages.success(request, 'Comment approved.')
    return redirect('dashboard:moderate_comments')


@staff_member_required
@require_POST
def mark_comment_spam(request, comment_id):
    """Flag a comment as spam."""
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_spam = True
    comment.is_approved = False
    comment.save(update_fields=['is_approved', 'is_spam', 'updated_at'])
    messages.success(request, 'Comment marked as spam.')
    return redirect('dashboard:moderate_comments')


@staff_member_required
@require_POST
def delete_comment(request, comment_id):
    """Delete a comment from the moderation panel."""
    comment = get_object_or_404(Comment, id=comment_id)
    comment.delete()
    messages.success(request, 'Comment deleted.')
    return redirect('dashboard:moderate_comments')


@staff_member_required
@require_POST
def review_report(request, report_id):
    """Mark a comment report as reviewed."""
    report = get_object_or_404(CommentReport, id=report_id)
    report.is_reviewed = True
    report.reviewed_by = request.user
    report.reviewed_at = timezone.now()
    report.save(update_fields=['is_reviewed', 'reviewed_by', 'reviewed_at', 'updated_at'])
    messages.success(request, 'Report marked as reviewed.')
    return redirect('dashboard:home')
