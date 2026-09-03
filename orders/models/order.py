from django.contrib.auth import (
    get_user_model,
)


from django.db import (
    models,
)
from django.urls import (
    reverse,
)


from common.models import (
    TimeStampedModel,
)


from ..enums import (
    OrderStatus,
)


from .snapshot import (
    CustomerSnapshot,
    AddressSnapshot,
    ShippingMethodSnapshot,
)


User = get_user_model()


# =========================================================
# Order Number
# =========================================================


def generate_order_number():
    from uuid import (
        uuid4,
    )

    return (
        f"ORD-"
        f"{uuid4().hex[:12].upper()}"
    )


# =========================================================
# Order
# =========================================================


class Order(
    TimeStampedModel,
):

    # =====================================================
    # User
    # =====================================================

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    # =====================================================
    # Order Number
    # =====================================================

    order_number = models.CharField(
        verbose_name="شماره سفارش",
        max_length=50,
        unique=True,
        db_index=True,
        editable=False,
    )

    # =====================================================
    # Snapshots
    # =====================================================

    customer_snapshot = models.ForeignKey(
        CustomerSnapshot,
        verbose_name="اسنپ‌ شات مشتری",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    address_snapshot = models.ForeignKey(
        AddressSnapshot,
        verbose_name="اسنپ‌ شات آدرس",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    shipping_method_snapshot = models.ForeignKey(
        ShippingMethodSnapshot,
        verbose_name="اسنپ‌ شات روش ارسال",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    # =====================================================
    # Financial Snapshot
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
        verbose_name="وضعیت سفارش",
        max_length=30,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        db_index=True,
    )

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        if not self.order_number:

            self.order_number = (
                generate_order_number()
            )

        super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # URL
    # =====================================================

    def get_absolute_url(self):

        return reverse(
            "order-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"سفارش #{self.order_number}"
        )

    class Meta:

        verbose_name = (
            "سفارش"
        )

        verbose_name_plural = (
            "سفارش‌ها"
        )

        ordering = (
            "-created_date",
        )
