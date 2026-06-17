"""
Comments URLs
"""

from django.urls import path
from . import views

app_name = 'comments'

urlpatterns = [
    path('add/<slug:post_slug>/', views.add_comment, name='add_comment'),
    path('edit/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    path('delete/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    path('vote/<int:comment_id>/', views.vote_comment, name='vote_comment'),
    path('report/<int:comment_id>/', views.report_comment, name='report_comment'),
]
