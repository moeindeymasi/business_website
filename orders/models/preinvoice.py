from django.contrib.auth import (
    get_user_model,
)

from django.db import models

from common.models import (
    TimeStampedModel,
)

from ..enums import (
    PreInvoiceStatus,
)

from .snapshot import (
    CustomerSnapshot,
    AddressSnapshot,
    ShippingMethodSnapshot,
)

User = get_user_model()


# =========================================================
# PreInvoice
# =========================================================


class PreInvoice(
    TimeStampedModel,
):

    # =====================================================
    # User
    # =====================================================

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.PROTECT,
        related_name="preinvoices",
    )

    # =====================================================
    # Snapshots
    # =====================================================

    customer_snapshot = models.ForeignKey(
        CustomerSnapshot,
        verbose_name="اسنپ‌شات مشتری",
        on_delete=models.PROTECT,
        related_name="preinvoices",
    )

    address_snapshot = models.ForeignKey(
        AddressSnapshot,
        verbose_name="اسنپ‌شات آدرس",
        on_delete=models.PROTECT,
        related_name="preinvoices",
    )

    shipping_method_snapshot = models.ForeignKey(
        ShippingMethodSnapshot,
        verbose_name="اسنپ‌شات روش ارسال",
        on_delete=models.PROTECT,
        related_name="preinvoices",
    )

    # =====================================================
    # Financial
    # =====================================================

    subtotal = models.DecimalField(
        verbose_name="مبلغ آیتم‌ها (با تخفیف محصولات)",
        max_digits=18,
        decimal_places=0,
    )

    original_total = models.DecimalField(
        verbose_name="قیمت اصلی کل (بدون تخفیف)",
        max_digits=18,
        decimal_places=0,
        default=0,
    )

    items_discount_amount = models.DecimalField(
        verbose_name="مبلغ تخفیف محصولات",
        max_digits=18,
        decimal_places=0,
        default=0,
    )

    personal_discount_amount = models.DecimalField(
        verbose_name="مبلغ تخفیف شخصی",
        max_digits=18,
        decimal_places=0,
        default=0,
    )

    discount_amount = models.DecimalField(
        verbose_name="مبلغ کل تخفیف",
        max_digits=18,
        decimal_places=0,
        default=0,
    )

    discount_percent = models.DecimalField(
        verbose_name="درصد کل تخفیف",
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    discount_code = models.CharField(
        verbose_name="کد تخفیف",
        max_length=100,
        blank=True,
        null=True,
    )

    total = models.DecimalField(
        verbose_name="مبلغ نهایی قابل پرداخت",
        max_digits=18,
        decimal_places=0,
    )

    # =====================================================
    # Status
    # =====================================================

    status = models.CharField(
        verbose_name="وضعیت",
        max_length=30,
        choices=PreInvoiceStatus.choices,
        default=PreInvoiceStatus.PENDING,
        db_index=True,
    )

    class Meta:

        verbose_name = (
            "پیش‌فاکتور"
        )

        verbose_name_plural = (
            "پیش‌فاکتورها"
        )

        ordering = (
            "-created_date",
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"پیش‌فاکتور #{self.pk}"
        )
