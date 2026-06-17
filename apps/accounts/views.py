"""
User views for profile and authentication
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import DetailView
from .models import User
from .forms import UserProfileForm


@login_required
def profile_view(request):
    """User profile view"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    context = {
        'form': form,
        'user': request.user
    }
    return render(request, 'accounts/profile.html', context)


class PublicProfileView(DetailView):
    """Public user profile view"""
    model = User
    template_name = 'accounts/public_profile.html'
    context_object_name = 'profile_user'
    slug_field = 'username'
    slug_url_kwarg = 'username'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        
        # Get user's published posts
        context['posts'] = user.posts.filter(status='published').order_by('-published_at')[:5]
        
        # Get user's recent comments
        context['comments'] = user.comments.filter(is_approved=True).order_by('-created_at')[:5]
        
        return context
