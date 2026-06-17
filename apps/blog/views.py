"""
Blog views
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, DetailView
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Post, Category, PostView, Bookmark, Newsletter
from apps.core.utils import get_client_ip


class PostListView(ListView):
    """List all published posts"""
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Post.objects.filter(
            status='published',
            published_at__lte=timezone.now()
        ).select_related('author', 'category').prefetch_related('tags')
        
        # Search functionality
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(excerpt__icontains=query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_posts'] = Post.objects.filter(
            status='published',
            is_featured=True
        )[:3]
        context['categories'] = Category.objects.annotate(
            post_count=Count('posts', filter=Q(posts__status='published'))
        ).filter(post_count__gt=0)
        return context


class PostDetailView(DetailView):
    """Post detail view"""
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'
    
    def get_queryset(self):
        return Post.objects.filter(status='published').select_related('author', 'category')
    
    def get_object(self):
        obj = super().get_object()
        
        # Track unique views
        ip_address = get_client_ip(self.request)
        user = self.request.user if self.request.user.is_authenticated else None
        
        PostView.objects.get_or_create(
            post=obj,
            ip_address=ip_address,
            defaults={'user': user}
        )
        
        # Increment total views
        obj.increment_views()
        
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.object
        
        # Related posts
        context['related_posts'] = post.get_related_posts()
        
        # Check if user bookmarked
        if self.request.user.is_authenticated:
            context['is_bookmarked'] = Bookmark.objects.filter(
                user=self.request.user,
                post=post
            ).exists()
        
        # Comments
        context['comments'] = post.comments.filter(
            is_approved=True,
            parent=None
        ).select_related('user').prefetch_related('replies')
        
        return context


class CategoryDetailView(ListView):
    """Category posts view"""
    template_name = 'blog/category_detail.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Post.objects.filter(
            category=self.category,
            status='published'
        ).select_related('author', 'category')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


class TagDetailView(ListView):
    """Tag posts view"""
    template_name = 'blog/tag_detail.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        self.tag = self.kwargs['tag']
        return Post.objects.filter(
            tags__name__in=[self.tag],
            status='published'
        ).select_related('author', 'category')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        return context


@login_required
def bookmark_post(request, slug):
    """Toggle bookmark for a post"""
    post = get_object_or_404(Post, slug=slug)
    
    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user,
        post=post
    )
    
    if not created:
        bookmark.delete()
        messages.success(request, 'Bookmark removed.')
    else:
        messages.success(request, 'Post bookmarked!')
    
    return redirect(post.get_absolute_url())


@login_required
def bookmarks_list(request):
    """List user's bookmarks"""
    bookmarks = Bookmark.objects.filter(
        user=request.user
    ).select_related('post', 'post__author', 'post__category')
    
    context = {
        'bookmarks': bookmarks
    }
    return render(request, 'blog/bookmarks_list.html', context)


def newsletter_subscribe(request):
    """Newsletter subscription"""
    if request.method == 'POST':
        email = request.POST.get('email')
        
        if email:
            newsletter, created = Newsletter.objects.get_or_create(email=email)
            
            if created:
                messages.success(request, 'Successfully subscribed to newsletter!')
            else:
                if not newsletter.is_active:
                    newsletter.is_active = True
                    newsletter.save()
                    messages.success(request, 'Newsletter subscription reactivated!')
                else:
                    messages.info(request, 'You are already subscribed.')
        else:
            messages.error(request, 'Please provide a valid email address.')
    
    return redirect('blog:home')


def search_view(request):
    """Search posts"""
    query = request.GET.get('q', '')
    posts = []
    
    if query:
        posts = Post.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(excerpt__icontains=query),
            status='published'
        ).select_related('author', 'category')
    
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'query': query,
        'posts': page_obj,
        'total_results': posts.count() if posts else 0
    }
    return render(request, 'blog/search_results.html', context)
