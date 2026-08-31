from django.db import models

from common.models import (
    TimeStampedModel,
)

from .enums import (
    PaymentAttemptStatus,
)

from orders.models.order import (
    Order,
)


class PaymentAttempt(
    TimeStampedModel,
):

    # =====================================================
    # Order
    # =====================================================

    order = models.ForeignKey(
        Order,
        verbose_name="سفارش",
        on_delete=models.PROTECT,
        related_name="payment_attempts",
    )

    # =====================================================
    # Gateway
    # =====================================================

    gateway = models.CharField(
        verbose_name="درگاه پرداخت",
        max_length=100,
    )

    # =====================================================
    # Amount Snapshot
    # =====================================================

    amount = models.DecimalField(
        verbose_name="مبلغ پرداخت",
        max_digits=18,
        decimal_places=0,
    )

    # =====================================================
    # Status
    # =====================================================

    status = models.CharField(
        verbose_name="وضعیت پرداخت",
        max_length=30,
        choices=PaymentAttemptStatus.choices,
        default=PaymentAttemptStatus.PENDING,
        db_index=True,
    )

    # =====================================================
    # Gateway Data
    # =====================================================

    authority = models.CharField(
        verbose_name="شناسه درگاه",
        max_length=255,
        blank=True,
        null=True,
        db_index=True,
    )

    tracking_code = models.CharField(
        verbose_name="کد پیگیری",
        max_length=255,
        blank=True,
        null=True,
    )

    # =====================================================
    # Expiration
    # =====================================================

    expires_date = models.DateTimeField(
        verbose_name="زمان انقضای پرداخت",
        null=True,
        blank=True,
        db_index=True,
    )

    # =====================================================
    # Callback Idempotency
    # =====================================================

    callback_received = models.BooleanField(
        verbose_name="callback دریافت شده",
        default=False,
    )

    callback_data = models.JSONField(
        verbose_name="اطلاعات callback",
        blank=True,
        null=True,
    )

    # =====================================================
    # Security
    # =====================================================

    ip_address = models.GenericIPAddressField(
        verbose_name="IP",
        blank=True,
        null=True,
    )

    user_agent = models.TextField(
        verbose_name="User Agent",
        blank=True,
        null=True,
    )

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"Payment Attempt #{self.pk}"
        )

    class Meta:

        verbose_name = (
            "تلاش پرداخت"
        )

        verbose_name_plural = (
            "تلاش‌های پرداخت"
        )

        ordering = (
            "-created_date",
        )
