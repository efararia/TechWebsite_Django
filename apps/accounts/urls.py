"""
Accounts URLs
"""

from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('profile/', views.profile_view, name='profile'),
    path('user/<slug:username>/', views.PublicProfileView.as_view(), name='public_profile'),
]
