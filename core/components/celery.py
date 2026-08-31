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
# Celery Beat Settings
# ===================================

CELERY_BEAT_SCHEDULE = {

    "refresh-automatic-discounts": {
        "task": (
            "discounts.tasks."
            "refresh_automatic_discounts"
        ),
        "schedule": 300.0,
    },

    "expire-expired-reservations": {
        "task": (
            "orders.expire_expired_reservations"
        ),
        "schedule": 60.0,
    },

    "expire-expired-payment_attempts": {
        "task": (
            "payment.expire_expired_payment_attempts"
        ),
        "schedule": 60.0,
    },

}

# ===================================
# Automatic Discount Celery Settings
# ===================================

AUTOMATIC_DISCOUNT_CELERY_THRESHOLD = 500

# ===================================
# MERGE GUEST CART Celery Settings
# ===================================

MERGE_GUEST_CART_CELERY_THRESHOLD = 50
