"""
Comment views
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from apps.blog.models import Post
from .models import Comment, CommentLike, CommentReport
from .forms import CommentForm, CommentReportForm


@login_required
def add_comment(request, post_slug):
    """Add comment to post"""
    post = get_object_or_404(Post, slug=post_slug, status='published')
    
    if not post.allow_comments:
        messages.error(request, 'Comments are disabled for this post.')
        return redirect(post.get_absolute_url())
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        parent_id = request.POST.get('parent_id')
        
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            
            # Handle nested replies
            if parent_id:
                parent_comment = get_object_or_404(Comment, id=parent_id)
                comment.parent = parent_comment
            
            # Auto-approve for staff users
            if request.user.is_staff:
                comment.is_approved = True
            
            comment.save()
            
            if comment.is_approved:
                messages.success(request, 'Comment posted successfully!')
            else:
                messages.info(request, 'Comment submitted for moderation.')
            
            return redirect(post.get_absolute_url() + f'#comment-{comment.id}')
    
    return redirect(post.get_absolute_url())


@login_required
def edit_comment(request, comment_id):
    """Edit comment (within 5 minutes)"""
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    
    # Check if within edit time limit (5 minutes)
    time_diff = timezone.now() - comment.created_at
    if time_diff.total_seconds() > 300:  # 5 minutes
        messages.error(request, 'Edit time limit exceeded (5 minutes).')
        return redirect(comment.post.get_absolute_url())
    
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.is_edited = True
            comment.edited_at = timezone.now()
            comment.save()
            messages.success(request, 'Comment updated successfully!')
            return redirect(comment.post.get_absolute_url() + f'#comment-{comment.id}')
    else:
        form = CommentForm(instance=comment)
    
    context = {
        'form': form,
        'comment': comment
    }
    return render(request, 'comments/edit_comment.html', context)


@login_required
def delete_comment(request, comment_id):
    """Delete comment (only own comments)"""
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    post_url = comment.post.get_absolute_url()
    
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Comment deleted successfully!')
        return redirect(post_url)
    
    return redirect(post_url)


@login_required
def vote_comment(request, comment_id):
    """Like/Dislike comment"""
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        vote_type = request.POST.get('vote_type')
        
        if vote_type not in ['like', 'dislike']:
            return JsonResponse({'error': 'Invalid vote type'}, status=400)
        
        # Get or create vote
        vote, created = CommentLike.objects.get_or_create(
            comment=comment,
            user=request.user,
            defaults={'vote_type': vote_type}
        )
        
        if not created:
            # Toggle vote
            if vote.vote_type == vote_type:
                # Remove vote
                vote.delete()
                action = 'removed'
            else:
                # Change vote
                vote.vote_type = vote_type
                vote.save()
                action = 'changed'
        else:
            action = 'added'
        
        # Update counts
        comment.likes_count = comment.votes.filter(vote_type='like').count()
        comment.dislikes_count = comment.votes.filter(vote_type='dislike').count()
        comment.save()
        
        return JsonResponse({
            'action': action,
            'likes_count': comment.likes_count,
            'dislikes_count': comment.dislikes_count
        })
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def report_comment(request, comment_id):
    """Report abusive comment"""
    comment = get_object_or_404(Comment, id=comment_id)
    
    # Check if already reported
    if CommentReport.objects.filter(comment=comment, reported_by=request.user).exists():
        messages.info(request, 'You have already reported this comment.')
        return redirect(comment.post.get_absolute_url())
    
    if request.method == 'POST':
        form = CommentReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.comment = comment
            report.reported_by = request.user
            report.save()
            messages.success(request, 'Comment reported. Thank you for helping keep our community safe!')
            return redirect(comment.post.get_absolute_url())
    else:
        form = CommentReportForm()
    
    context = {
        'form': form,
        'comment': comment
    }
    return render(request, 'comments/report_comment.html', context)
