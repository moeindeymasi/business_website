from django.db import models

# =========================================================
# Payment Status
# =========================================================


class PaymentAttemptStatus(
    models.TextChoices,
):

    PENDING = (
        "PENDING",
        "در انتظار پرداخت",
    )

    PAID = (
        "PAID",
        "موفق",
    )

    FAILED = (
        "FAILED",
        "ناموفق",
    )

    EXPIRED = (
        "EXPIRED",
        "منقضی شده",
    )

    CANCELLED = (
        "CANCELLED",
        "لغو شده",
    )

# =========================================================
# Payment Confirmation Type
# =========================================================


class PaymentConfirmationType(
    models.TextChoices,
):

    INVENTORY_CHANGED = (
        "inventory_changed",
        "موجودی تغییر کرده است",
    )

    PRICE_CHANGED = (
        "price_changed",
        "قیمت تغییر کرده است",
    )

    INVENTORY_AND_PRICE_CHANGED = (
        "inventory_and_price_changed",
        "موجودی و قیمت تغییر کرده است",
    )
