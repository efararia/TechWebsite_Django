"""
Comment models - Nested comments with moderation
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from mptt.models import MPTTModel, TreeForeignKey
from apps.core.models import TimeStampedModel
from apps.blog.models import Post

User = get_user_model()


class Comment(MPTTModel, TimeStampedModel):
    """
    Nested comment model using django-mptt
    """
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name=_('Post'))
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name=_('User'))
    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name=_('Parent Comment')
    )
    
    content = models.TextField(_('Content'))
    
    # Moderation
    is_approved = models.BooleanField(_('Approved'), default=False)
    is_spam = models.BooleanField(_('Spam'), default=False)
    
    # Engagement
    likes_count = models.PositiveIntegerField(_('Likes'), default=0)
    dislikes_count = models.PositiveIntegerField(_('Dislikes'), default=0)
    
    # Edit tracking
    is_edited = models.BooleanField(_('Edited'), default=False)
    edited_at = models.DateTimeField(_('Edited At'), null=True, blank=True)
    
    class MPTTMeta:
        order_insertion_by = ['created_at']
    
    class Meta:
        verbose_name = _('Comment')
        verbose_name_plural = _('Comments')
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post', 'is_approved']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.user.username} on {self.post.title}"
    
    def get_replies_count(self):
        """Get number of replies"""
        return self.get_descendant_count()


class CommentLike(TimeStampedModel):
    """
    Comment likes/dislikes
    """
    VOTE_CHOICES = [
        ('like', _('Like')),
        ('dislike', _('Dislike')),
    ]
    
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comment_votes')
    vote_type = models.CharField(_('Vote Type'), max_length=10, choices=VOTE_CHOICES)
    
    class Meta:
        verbose_name = _('Comment Like')
        verbose_name_plural = _('Comment Likes')
        unique_together = ['comment', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.vote_type} - {self.comment.id}"


class CommentReport(TimeStampedModel):
    """
    Report abusive comments
    """
    REASON_CHOICES = [
        ('spam', _('Spam')),
        ('harassment', _('Harassment')),
        ('hate_speech', _('Hate Speech')),
        ('inappropriate', _('Inappropriate Content')),
        ('other', _('Other')),
    ]
    
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='reports')
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comment_reports')
    reason = models.CharField(_('Reason'), max_length=20, choices=REASON_CHOICES)
    description = models.TextField(_('Description'), blank=True)
    
    # Moderation
    is_reviewed = models.BooleanField(_('Reviewed'), default=False)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_reports'
    )
    reviewed_at = models.DateTimeField(_('Reviewed At'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Comment Report')
        verbose_name_plural = _('Comment Reports')
        unique_together = ['comment', 'reported_by']
    
    def __str__(self):
        return f"Report by {self.reported_by.username} - {self.reason}"
