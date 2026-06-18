"""
Dashboard URLs
"""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('moderate-comments/', views.moderate_comments, name='moderate_comments'),
    path('analytics/', views.analytics_view, name='analytics'),

    # Moderation actions (POST only)
    path('comments/<int:comment_id>/approve/', views.approve_comment, name='approve_comment'),
    path('comments/<int:comment_id>/spam/', views.mark_comment_spam, name='mark_comment_spam'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('reports/<int:report_id>/review/', views.review_report, name='review_report'),
]
