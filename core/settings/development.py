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

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
