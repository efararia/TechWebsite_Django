"""
Blog URLs
"""

from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.PostListView.as_view(), name='home'),
    path('post/<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    path('tag/<slug:tag>/', views.TagDetailView.as_view(), name='tag_detail'),
    path('search/', views.search_view, name='search'),
    path('bookmark/<slug:slug>/', views.bookmark_post, name='bookmark_post'),
    path('bookmarks/', views.bookmarks_list, name='bookmarks_list'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
]
