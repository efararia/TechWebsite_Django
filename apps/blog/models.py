"""
Blog models - Post, Category, Tag
"""

from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from mptt.models import MPTTModel, TreeForeignKey
from taggit.managers import TaggableManager
from apps.core.models import TimeStampedModel
from apps.core.utils import generate_unique_slug, calculate_reading_time

User = get_user_model()


class Category(MPTTModel, TimeStampedModel):
    """
    Hierarchical category model using django-mptt
    """
    name = models.CharField(_('Name'), max_length=100, unique=True)
    slug = models.SlugField(_('Slug'), max_length=100, unique=True)
    description = models.TextField(_('Description'), blank=True)
    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_('Parent Category')
    )
    color = models.CharField(_('Color Code'), max_length=7, default='#3B82F6', help_text='Hex color code')
    is_featured = models.BooleanField(_('Featured'), default=False)
    order = models.IntegerField(_('Order'), default=0)
    
    # SEO fields
    meta_description = models.CharField(_('Meta Description'), max_length=160, blank=True)
    meta_keywords = models.CharField(_('Meta Keywords'), max_length=255, blank=True)
    
    class MPTTMeta:
        order_insertion_by = ['order', 'name']
    
    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(Category, self.name, self)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:category_detail', kwargs={'slug': self.slug})
    
    def get_post_count(self):
        """Get number of published posts in this category"""
        return self.posts.filter(status='published').count()


class Post(TimeStampedModel):
    """
    Blog post model
    """
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('published', _('Published')),
        ('scheduled', _('Scheduled')),
    ]
    
    title = models.CharField(_('Title'), max_length=200)
    slug = models.SlugField(_('Slug'), max_length=200, unique=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts', verbose_name=_('Author'))
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='posts', verbose_name=_('Category'))
    tags = TaggableManager(verbose_name=_('Tags'), blank=True)
    
    excerpt = models.TextField(_('Excerpt'), max_length=300, help_text='Short description for preview')
    content = models.TextField(_('Content'))
    
    featured_image = models.ImageField(_('Featured Image'), upload_to='posts/featured/', blank=True, null=True)
    
    status = models.CharField(_('Status'), max_length=10, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(_('Published At'), null=True, blank=True)
    scheduled_at = models.DateTimeField(_('Scheduled At'), null=True, blank=True)
    
    is_featured = models.BooleanField(_('Featured'), default=False)
    allow_comments = models.BooleanField(_('Allow Comments'), default=True)
    
    # Analytics
    views_count = models.PositiveIntegerField(_('Views Count'), default=0)
    reading_time = models.PositiveIntegerField(_('Reading Time (minutes)'), default=1)
    
    # SEO fields
    meta_description = models.CharField(_('Meta Description'), max_length=160, blank=True)
    meta_keywords = models.CharField(_('Meta Keywords'), max_length=255, blank=True)
    
    class Meta:
        verbose_name = _('Post')
        verbose_name_plural = _('Posts')
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['status']),
            models.Index(fields=['slug']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(Post, self.title, self)
        
        # Auto-calculate reading time
        self.reading_time = calculate_reading_time(self.content)
        
        # Set published_at when status changes to published
        if self.status == 'published' and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})
    
    def increment_views(self):
        """Increment post views count"""
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    def get_related_posts(self, count=5):
        """Get related posts based on tags and category"""
        related = Post.objects.filter(
            status='published'
        ).exclude(id=self.id)
        
        # Filter by same category
        if self.category:
            related = related.filter(category=self.category)
        
        # Filter by similar tags
        tag_ids = self.tags.values_list('id', flat=True)
        if tag_ids:
            related = related.filter(tags__in=tag_ids).distinct()
        
        return related[:count]


class PostView(models.Model):
    """
    Track unique post views by IP
    """
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='unique_views')
    ip_address = models.GenericIPAddressField(_('IP Address'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    viewed_at = models.DateTimeField(_('Viewed At'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Post View')
        verbose_name_plural = _('Post Views')
        unique_together = ['post', 'ip_address']
    
    def __str__(self):
        return f"{self.post.title} - {self.ip_address}"


class Bookmark(TimeStampedModel):
    """
    User bookmarks for posts
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='bookmarks')
    
    class Meta:
        verbose_name = _('Bookmark')
        verbose_name_plural = _('Bookmarks')
        unique_together = ['user', 'post']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.post.title}"


class Newsletter(TimeStampedModel):
    """
    Newsletter subscription
    """
    email = models.EmailField(_('Email'), unique=True)
    is_active = models.BooleanField(_('Active'), default=True)
    
    class Meta:
        verbose_name = _('Newsletter Subscription')
        verbose_name_plural = _('Newsletter Subscriptions')
    
    def __str__(self):
        return self.email
