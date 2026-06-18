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

# Use plain static storage in development (no manifest required, unlike the
# compressed-manifest storage used in production).
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

# Django Debug Toolbar
DEBUG_TOOLBAR_CONFIG = {
    'SHOW_TOOLBAR_CALLBACK': lambda request: DEBUG,
}
