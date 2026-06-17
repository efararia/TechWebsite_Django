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
]
