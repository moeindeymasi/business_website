"""
Django settings for core project.

Business Website
Django 5.2.x
"""

from pathlib import Path
from decouple import config


# ============================================================
# IMPORT COMPONENT SETTINGS
# ============================================================

from .components.authentication import *
from .components.cache import *
from .components.celery import *
from .components.ckeditor import *
from .components.database import *
from .components.email import *
from .components.jwt import *
from .components.log import *
from .components.rest_framework import *
from .components.sms import *
from .components.spectacular import *
from .components.app_config import *


# ============================================================
# BASE DIRECTORY
# ============================================================

# مسیر اصلی پروژه.
#
# ساختار مورد انتظار:
#
# project/
# ├── manage.py
# ├── .env
# └── core/
#     └── settings.py
#
BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# DJANGO CORE SETTINGS
# ============================================================


# ============================================================
# SECRET KEY
# ============================================================

# کلید اصلی Django برای موارد امنیتی مختلف.
#
# این مقدار باید فقط از .env خوانده شود
# و نباید داخل Git قرار بگیرد.

SECRET_KEY = config("SECRET_KEY")


# ============================================================
# DEBUG
# ============================================================

# Development:
# DEBUG=True
#
# Production:
# DEBUG=False
#
# در Production حتماً باید False باشد.

DEBUG = config(
    "DEBUG",
    default=False,
    cast=bool,
)


# ============================================================
# ALLOWED HOSTS
# ============================================================

# دامنه‌ها و Hostهایی که Django اجازه دریافت Request
# از آن‌ها را می‌دهد.
#
# مقدار از .env خوانده می‌شود.
#
# مثال:
#
# ALLOWED_HOSTS=localhost,127.0.0.1
#
# یا Production:
#
# ALLOWED_HOSTS=valiasrstore.com,www.valiasrstore.com,api.valiasrstore.com

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1",
    cast=lambda value: [
        host.strip()
        for host in value.split(",")
        if host.strip()
    ],
)


# ============================================================
# APPLICATION DEFINITION
# ============================================================

INSTALLED_APPS = [

    # --------------------------------------------------------
    # Django
    # --------------------------------------------------------

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",

    # --------------------------------------------------------
    # Authentication
    # --------------------------------------------------------

    "allauth",
    "allauth.account",
    "allauth.socialaccount",

    # --------------------------------------------------------
    # Django REST Framework
    # --------------------------------------------------------

    "rest_framework",
    "rest_framework.authtoken",

    # --------------------------------------------------------
    # JWT
    # --------------------------------------------------------

    "rest_framework_simplejwt.token_blacklist",

    # --------------------------------------------------------
    # Filters
    # --------------------------------------------------------

    "django_filters",

    # --------------------------------------------------------
    # API Documentation
    # --------------------------------------------------------

    "drf_spectacular",
    "drf_spectacular_sidecar",

    # --------------------------------------------------------
    # Authentication API
    # --------------------------------------------------------

    "dj_rest_auth",
    "dj_rest_auth.registration",

    # --------------------------------------------------------
    # CKEditor
    # --------------------------------------------------------

    "django_ckeditor_5",

    # --------------------------------------------------------
    # CORS
    # --------------------------------------------------------

    "corsheaders",

    # --------------------------------------------------------
    # Celery Beat
    # --------------------------------------------------------

    "django_celery_beat",

    # --------------------------------------------------------
    # Project Apps
    # --------------------------------------------------------

    "accounts.apps.AccountsConfig",
    "blog.apps.BlogConfig",
    "cms.apps.CmsConfig",
    "common.apps.CommonConfig",
    "communication.apps.CommunicationConfig",
    "discounts.apps.DiscountsConfig",
    "gallery.apps.GalleryConfig",
    "notifications.apps.NotificationsConfig",
    "products.apps.ProductsConfig",
    "search.apps.SearchConfig",
    "services.apps.ServicesConfig",
    "cart.apps.CartConfig",
    "orders.apps.OrdersConfig",
    "payment.apps.PaymentConfig",
]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [

    # --------------------------------------------------------
    # Django Security
    # --------------------------------------------------------

    "django.middleware.security.SecurityMiddleware",

    # --------------------------------------------------------
    # Sessions
    # --------------------------------------------------------

    "django.contrib.sessions.middleware.SessionMiddleware",

    # --------------------------------------------------------
    # CORS
    # --------------------------------------------------------

    "corsheaders.middleware.CorsMiddleware",

    # --------------------------------------------------------
    # Common HTTP
    # --------------------------------------------------------

    "django.middleware.common.CommonMiddleware",

    # --------------------------------------------------------
    # CSRF
    # --------------------------------------------------------

    "django.middleware.csrf.CsrfViewMiddleware",

    # --------------------------------------------------------
    # Authentication
    # --------------------------------------------------------

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    # --------------------------------------------------------
    # Project Middlewares
    # --------------------------------------------------------

    "common.middlewares.correlation.CorrelationIdMiddleware",
    "common.middlewares.security_block.SecurityBlockMiddleware",
    "common.middlewares.log.RequestLoggingMiddleware",

    # --------------------------------------------------------
    # Messages
    # --------------------------------------------------------

    "django.contrib.messages.middleware.MessageMiddleware",

    # --------------------------------------------------------
    # Clickjacking Protection
    # --------------------------------------------------------

    "django.middleware.clickjacking.XFrameOptionsMiddleware",

    # --------------------------------------------------------
    # Allauth
    # --------------------------------------------------------

    "allauth.account.middleware.AccountMiddleware",
]


# ============================================================
# URL CONFIGURATION
# ============================================================

ROOT_URLCONF = "core.urls"


# ============================================================
# TEMPLATES
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ============================================================
# WSGI
# ============================================================

WSGI_APPLICATION = "core.wsgi.application"


# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME":
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator",
    },
    {
        "NAME":
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator",
    },
    {
        "NAME":
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator",
    },
    {
        "NAME":
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator",
    },
]


# ============================================================
# INTERNATIONALIZATION
# ============================================================

# زبان اصلی پروژه.

LANGUAGE_CODE = "fa-ir"

# منطقه زمانی پروژه.

TIME_ZONE = "Asia/Tehran"

# فعال بودن سیستم ترجمه Django.

USE_I18N = True

# فعلاً مطابق ساختار فعلی پروژه:
# datetimeها با timezone-aware mode کار نمی‌کنند.

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

# URL فایل‌های Static.

STATIC_URL = "static/"

# محل جمع شدن Staticها توسط:
#
# python manage.py collectstatic

STATIC_ROOT = BASE_DIR / "staticfiles"

# پوشه Static اصلی پروژه.

STATICFILES_DIRS = [
    BASE_DIR / "static",
]


# ============================================================
# MEDIA FILES
# ============================================================

# URL فایل‌های آپلودی کاربران.

MEDIA_URL = "media/"

# محل ذخیره فایل‌های آپلودی.

MEDIA_ROOT = BASE_DIR / "media"


# ============================================================
# DEFAULT PRIMARY KEY
# ============================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ============================================================
# CUSTOM USER MODEL
# ============================================================

# مدل User سفارشی پروژه.

AUTH_USER_MODEL = "accounts.User"


# ============================================================
# DJANGO SITES
# ============================================================

# شناسه Site مورد استفاده توسط django.contrib.sites.

SITE_ID = 1


# ============================================================
# HTTPS / SSL
# ============================================================

# آیا Django درخواست‌های HTTP را به HTTPS Redirect کند؟
#
# Development:
# False
#
# Production:
# True

SECURE_SSL_REDIRECT = config(
    "SECURE_SSL_REDIRECT",
    default=False,
    cast=bool,
)


# ============================================================
# SESSION COOKIE
# ============================================================

# اگر True باشد Session Cookie فقط روی HTTPS ارسال می‌شود.

SESSION_COOKIE_SECURE = config(
    "SESSION_COOKIE_SECURE",
    default=False,
    cast=bool,
)


# Session Cookie از طریق JavaScript قابل دسترسی نیست.

SESSION_COOKIE_HTTPONLY = config(
    "SESSION_COOKIE_HTTPONLY",
    default=True,
    cast=bool,
)


# کنترل ارسال Session Cookie در درخواست‌های Cross-Site.

SESSION_COOKIE_SAMESITE = config(
    "SESSION_COOKIE_SAMESITE",
    default="Lax",
)


# ============================================================
# CSRF COOKIE
# ============================================================

# اگر True باشد CSRF Cookie فقط روی HTTPS ارسال می‌شود.

CSRF_COOKIE_SECURE = config(
    "CSRF_COOKIE_SECURE",
    default=False,
    cast=bool,
)


# معمولاً False نگه داشته می‌شود تا JavaScript بتواند
# CSRF Token را بخواند و آن را در X-CSRFToken ارسال کند.

CSRF_COOKIE_HTTPONLY = config(
    "CSRF_COOKIE_HTTPONLY",
    default=False,
    cast=bool,
)


# کنترل ارسال CSRF Cookie در درخواست‌های Cross-Site.

CSRF_COOKIE_SAMESITE = config(
    "CSRF_COOKIE_SAMESITE",
    default="Lax",
)


# ============================================================
# CSRF TRUSTED ORIGINS
# ============================================================

# Originهایی که Django برای CSRF آن‌ها را Trusted می‌داند.
#
# CORS و CSRF دو سیستم جداگانه هستند.
#
# مثال:
#
# CSRF_TRUSTED_ORIGINS=https://example.com,https://www.example.com

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="",
    cast=lambda value: [
        origin.strip()
        for origin in value.split(",")
        if origin.strip()
    ],
)


# ============================================================
# CORS
# ============================================================

# Originهایی که اجازه ارسال درخواست Cross-Origin دارند.
#
# مثال:
#
# CORS_ALLOWED_ORIGINS=https://example.com,https://www.example.com

CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="",
    cast=lambda value: [
        origin.strip()
        for origin in value.split(",")
        if origin.strip()
    ],
)


# آیا تمام Originها اجازه CORS داشته باشند؟
#
# Production باید False باشد.

CORS_ALLOW_ALL_ORIGINS = config(
    "CORS_ALLOW_ALL_ORIGINS",
    default=False,
    cast=bool,
)


# آیا Credentialهایی مانند Cookie در CORS مجاز باشند؟

CORS_ALLOW_CREDENTIALS = config(
    "CORS_ALLOW_CREDENTIALS",
    default=True,
    cast=bool,
)


# HTTP Methodهای مجاز برای CORS.

CORS_ALLOW_METHODS = config(
    "CORS_ALLOW_METHODS",
    default="GET,POST,PUT,PATCH,DELETE,OPTIONS",
    cast=lambda value: [
        method.strip()
        for method in value.split(",")
        if method.strip()
    ],
)


# Headerهای مجاز در درخواست‌های CORS.

CORS_ALLOW_HEADERS = config(
    "CORS_ALLOW_HEADERS",
    default=(
        "accept,"
        "authorization,"
        "content-type,"
        "user-agent,"
        "x-csrftoken,"
        "x-requested-with,"
        "x-api-key"
    ),
    cast=lambda value: [
        header.strip()
        for header in value.split(",")
        if header.strip()
    ],
)


# Headerهایی که JavaScript اجازه دارد از Response بخواند.

CORS_EXPOSE_HEADERS = config(
    "CORS_EXPOSE_HEADERS",
    default=(
        "Content-Type,"
        "X-CSRFToken,"
        "X-RateLimit-Limit,"
        "X-RateLimit-Remaining"
    ),
    cast=lambda value: [
        header.strip()
        for header in value.split(",")
        if header.strip()
    ],
)


# مدت زمان Cache کردن پاسخ Preflight توسط Browser.
#
# 86400 = یک روز.

CORS_PREFLIGHT_MAX_AGE = config(
    "CORS_PREFLIGHT_MAX_AGE",
    default=86400,
    cast=int,
)


# ============================================================
# UPLOAD LIMITS
# ============================================================

# حداکثر حجم داده‌ای که Django قبل از انتقال به
# Temporary File در Memory نگه می‌دارد.
#
# مقدار پیش‌فرض:
# 5 MB

DATA_UPLOAD_MAX_MEMORY_SIZE = config(
    "DATA_UPLOAD_MAX_MEMORY_SIZE",
    default=5 * 1024 * 1024,
    cast=int,
)


# حداکثر تعداد Fieldهای یک Request.

DATA_UPLOAD_MAX_NUMBER_FIELDS = config(
    "DATA_UPLOAD_MAX_NUMBER_FIELDS",
    default=1000,
    cast=int,
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

# مدت زمانی که Django یک Database Connection را
# برای Requestهای بعدی reuse می‌کند.
#
# 0:
# اتصال در پایان هر Request بسته می‌شود.
#
# None:
# اتصال بدون محدودیت زمانی نگه داشته می‌شود.
#
# مقدار پیشنهادی فعلی:
# 60 ثانیه

CONN_MAX_AGE = config(
    "CONN_MAX_AGE",
    default=60,
    cast=int,
)


# ============================================================
# HSTS
# ============================================================

# مدت زمانی که Browser باید سایت را فقط با HTTPS باز کند.
#
# Development:
# 0
#
# Production:
# 31536000

SECURE_HSTS_SECONDS = config(
    "SECURE_HSTS_SECONDS",
    default=0,
    cast=int,
)


# آیا HSTS برای تمام Subdomainها نیز اعمال شود؟

SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=False,
    cast=bool,
)


# آیا Header مربوط به HSTS Preload ارسال شود؟
#
# فقط زمانی True باشد که تمام Subdomainها نیز HTTPS باشند
# و واقعاً قصد استفاده از HSTS Preload را داشته باشی.

SECURE_HSTS_PRELOAD = config(
    "SECURE_HSTS_PRELOAD",
    default=False,
    cast=bool,
)


# ============================================================
# SECURITY HEADERS
# ============================================================

# جلوگیری از MIME sniffing.
#
# در Production باید True باشد.
#
# Django جدید نیز این Header را به‌صورت پیش‌فرض فعال می‌کند،
# اما چون پروژه از .env کنترل می‌شود صریحاً تنظیمش می‌کنیم.

SECURE_CONTENT_TYPE_NOSNIFF = config(
    "SECURE_CONTENT_TYPE_NOSNIFF",
    default=True,
    cast=bool,
)


# ============================================================
# CLICKJACKING PROTECTION
# ============================================================

# جلوگیری از نمایش سایت داخل iframe سایت‌های دیگر.
#
# DENY:
# هیچ iframeای مجاز نیست.
#
# SAMEORIGIN:
# فقط iframe از همان Origin مجاز است.

X_FRAME_OPTIONS = config(
    "X_FRAME_OPTIONS",
    default="DENY",
)

# ============================================================
# END OF SETTINGS
# ============================================================

NGROK_URL = config(
    "NGROK_URL",
    default="",
)


if NGROK_URL:

    ALLOWED_HOSTS.append(
        NGROK_URL.replace(
            "https://",
            "",
        ).replace(
            "http://",
            "",
        ).rstrip("/"),
    )

    CSRF_TRUSTED_ORIGINS.append(
        NGROK_URL.rstrip("/"),
    )
