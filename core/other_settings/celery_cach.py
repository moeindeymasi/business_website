from decouple import config

# ===================================
# Celery Settings
# ===================================

# # اجرای مستقیم تسک‌ها بدون نیاز به ران کردن سلری و ورکر در لوکال
# CELERY_TASK_ALWAYS_EAGER = config(
#     "CELERY_TASK_ALWAYS_EAGER",
#     cast=bool,
#     default=False,
# )
# CELERY_TASK_EAGER_PROPAGATES = config(
#     "CELERY_TASK_EAGER_PROPAGATES",
#     cast=bool,
#     default=False,
# )

CELERY_BROKER_URL = config("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND")

# ===================================
# Caching Settings
# ===================================

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}

REST_FRAMEWORK_EXTENSIONS = {
    'DEFAULT_CACHE_RESPONSE_TIMEOUT': 60 * 60
}
