"""
User models - Custom User with profile
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TimeStampedModel
from apps.core.utils import generate_gravatar_url


class User(AbstractUser, TimeStampedModel):
    """
    Custom User model extending Django's AbstractUser
    """
    email = models.EmailField(_('Email Address'), unique=True)
    bio = models.TextField(_('Bio'), max_length=500, blank=True)
    avatar = models.ImageField(_('Avatar'), upload_to='avatars/', blank=True, null=True)
    website = models.URLField(_('Website'), blank=True)
    location = models.CharField(_('Location'), max_length=100, blank=True)
    
    # Social links
    github_url = models.URLField(_('GitHub URL'), blank=True)
    twitter_url = models.URLField(_('Twitter URL'), blank=True)
    linkedin_url = models.URLField(_('LinkedIn URL'), blank=True)
    
    # Two-Factor Authentication
    is_2fa_enabled = models.BooleanField(_('2FA Enabled'), default=False)
    
    # User preferences
    email_notifications = models.BooleanField(_('Email Notifications'), default=True)
    newsletter_subscription = models.BooleanField(_('Newsletter Subscription'), default=False)
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    def get_avatar_url(self):
        """Get user avatar URL or Gravatar"""
        if self.avatar:
            return self.avatar.url
        return generate_gravatar_url(self.email)

    def get_full_name_or_username(self):
        """Get full name if available, otherwise username"""
        full_name = self.get_full_name()
        return full_name if full_name else self.username


class UserActivity(TimeStampedModel):
    """
    Track user activities for analytics
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(_('Activity Type'), max_length=50)
    description = models.TextField(_('Description'))
    ip_address = models.GenericIPAddressField(_('IP Address'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('User Activity')
        verbose_name_plural = _('User Activities')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"
