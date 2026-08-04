# ===================================
# Import Other Settings
# ===================================
from .components.authentication import *
from .components.cache import *
from .components.celery import *
from .components.database import *
from .components.email import *
from .components.jwt import *
from .components.log import *
from .components.rest_framework import *
from .components.sms import *
from .components.spectacular import *
from .base import *

SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

X_FRAME_OPTIONS = "DENY"

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_BROWSER_XSS_FILTER = True
