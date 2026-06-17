"""
Comments admin configuration
"""

from django.contrib import admin
from django.utils.html import format_html
from mptt.admin import MPTTModelAdmin
from .models import Comment, CommentLike, CommentReport


@admin.register(Comment)
class CommentAdmin(MPTTModelAdmin):
    """Comment admin with MPTT tree structure"""
    
    list_display = ['user', 'post', 'content_preview', 'is_approved', 'is_spam', 'likes_count', 'created_at']
    list_filter = ['is_approved', 'is_spam', 'created_at']
    search_fields = ['content', 'user__username', 'post__title']
    readonly_fields = ['likes_count', 'dislikes_count', 'created_at', 'updated_at', 'edited_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (None, {
            'fields': ('post', 'user', 'parent', 'content')
        }),
        ('Moderation', {
            'fields': ('is_approved', 'is_spam')
        }),
        ('Engagement', {
            'fields': ('likes_count', 'dislikes_count')
        }),
        ('Edit Info', {
            'fields': ('is_edited', 'edited_at'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_comments', 'mark_as_spam', 'unapprove_comments']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
    
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True, is_spam=False)
        self.message_user(request, f'{queryset.count()} comments approved.')
    approve_comments.short_description = 'Approve selected comments'
    
    def mark_as_spam(self, request, queryset):
        queryset.update(is_spam=True, is_approved=False)
        self.message_user(request, f'{queryset.count()} comments marked as spam.')
    mark_as_spam.short_description = 'Mark as spam'
    
    def unapprove_comments(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, f'{queryset.count()} comments unapproved.')
    unapprove_comments.short_description = 'Unapprove comments'


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    """Comment likes admin"""
    
    list_display = ['user', 'comment', 'vote_type', 'created_at']
    list_filter = ['vote_type', 'created_at']
    search_fields = ['user__username', 'comment__content']
    readonly_fields = ['created_at', 'updated_at']
    
    def has_add_permission(self, request):
        return False


@admin.register(CommentReport)
class CommentReportAdmin(admin.ModelAdmin):
    """Comment reports admin"""
    
    list_display = ['comment_preview', 'reported_by', 'reason', 'is_reviewed', 'created_at']
    list_filter = ['reason', 'is_reviewed', 'created_at']
    search_fields = ['comment__content', 'reported_by__username', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('comment', 'reported_by', 'reason', 'description')
        }),
        ('Review', {
            'fields': ('is_reviewed', 'reviewed_by', 'reviewed_at')
        }),
    )
    
    actions = ['mark_as_reviewed']
    
    def comment_preview(self, obj):
        content = obj.comment.content[:50] + '...' if len(obj.comment.content) > 50 else obj.comment.content
        return format_html('<span title="{}">{}</span>', obj.comment.content, content)
    comment_preview.short_description = 'Comment'
    
    def mark_as_reviewed(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            is_reviewed=True,
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f'{queryset.count()} reports marked as reviewed.')
    mark_as_reviewed.short_description = 'Mark as reviewed'
