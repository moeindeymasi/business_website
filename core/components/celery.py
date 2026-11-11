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
        "schedule": config(
            "CELERY_BEAT_REFRESH_AUTOMATIC_DISCOUNTS_SCHEDULE",
            cast=float,
            default=300.0,
        ),
    },

    "deactivate-expired-automatic-discounts": {
        "task": (
            "discounts.tasks."
            "deactivate_expired_automatic_discounts"
        ),
        "schedule": config(
            "CELERY_BEAT_DEACTIVATE_EXPIRED_AUTOMATIC_DISCOUNTS_SCHEDULE",
            cast=float,
            default=300.0,
        ),
    },

    "expire-expired-reservations": {
        "task": (
            "orders.expire_expired_reservations"
        ),
        "schedule": config(
            "CELERY_BEAT_EXPIRE_EXPIRED_RESERVATIONS_SCHEDULE",
            cast=float,
            default=60.0,
        ),
    },

    "expire-expired-payment_attempts": {
        "task": (
            "payment.expire_expired_payment_attempts"
        ),
        "schedule": config(
            "CELERY_BEAT_EXPIRE_EXPIRED_PAYMENT_ATTEMPTS_SCHEDULE",
            cast=float,
            default=60.0,
        ),
    },

}

# ===================================
# Automatic Discount Celery Settings
# ===================================

AUTOMATIC_DISCOUNT_CELERY_THRESHOLD = config(
    "AUTOMATIC_DISCOUNT_CELERY_THRESHOLD",
    cast=int,
    default=500,
)

# ===================================
# MERGE GUEST CART Celery Settings
# ===================================

MERGE_GUEST_CART_CELERY_THRESHOLD = config(
    "MERGE_GUEST_CART_CELERY_THRESHOLD",
    cast=int,
    default=50,
)
