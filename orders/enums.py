from django.db import models


# =========================================================
# Order Status
# =========================================================


class OrderStatus(
    models.TextChoices,
):

    PENDING = (
        "PENDING",
        "در انتظار پرداخت",
    )

    PAYMENT_FAILED = (
        "PAYMENT_FAILED",
        "پرداخت ناموفق"
    )

    CONFIRMED = (
        "CONFIRMED",
        "تایید شده",
    )

    PROCESSING = (
        "PROCESSING",
        "در حال آماده سازی",
    )

    READY_TO_SHIP = (
        "READY_TO_SHIP",
        "آماده ارسال",
    )

    SHIPPED = (
        "SHIPPED",
        "ارسال شده",
    )

    DELIVERED = (
        "DELIVERED",
        "تحویل داده شده",
    )

    CANCELLED = (
        "CANCELLED",
        "لغو شده",
    )


# =========================================================
# PreInvoice Status
# =========================================================


class PreInvoiceStatus(
    models.TextChoices,
):

    STOCK_REQUEST_PENDING = (
        "STOCK_REQUEST_PENDING",
        "در انتظار موجود شدن محصولات",
    )

    PENDING = (
        "PENDING",
        "آماده تبدیل به سفارش",
    )

    CONFIRMED = (
        "CONFIRMED",
        "تایید شده",
    )

    CANCELLED = (
        "CANCELLED",
        "لغو شده",
    )

    CONVERTED = (
        "CONVERTED",
        "تبدیل شده به سفارش",
    )


# =========================================================
# Reservation Status
# =========================================================


class ReservationStatus(
    models.TextChoices,
):

    ACTIVE = (
        "ACTIVE",
        "فعال",
    )

    RELEASED = (
        "RELEASED",
        "آزاد شده",
    )

    EXPIRED = (
        "EXPIRED",
        "منقضی شده",
    )

    FINALIZED = (
        "FINALIZED",
        "نهایی شده",
    )


# =========================================================
# Availability Request Status
# =========================================================


class AvailabilityRequestStatus(
    models.TextChoices,
):

    PENDING = (
        "PENDING",
        "در انتظار بررسی",
    )

    APPROVED = (
        "APPROVED",
        "تایید شده",
    )

    REJECTED = (
        "REJECTED",
        "رد شده",
    )

    COMPLETED = (
        "COMPLETED",
        "تکمیل شده",
    )
