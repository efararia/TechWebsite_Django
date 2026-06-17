"""
Development settings - extends base settings
"""

from .base import *

# Debug mode
DEBUG = True

# Disable email verification in development
ACCOUNT_EMAIL_VERIFICATION = 'optional'

# Allow all hosts in development
ALLOWED_HOSTS = ['*']

# Use console email backend
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Django Debug Toolbar
DEBUG_TOOLBAR_CONFIG = {
    'SHOW_TOOLBAR_CALLBACK': lambda request: DEBUG,
}
