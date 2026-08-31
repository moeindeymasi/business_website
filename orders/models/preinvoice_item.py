from django.db import models


from common.models import (
    TimeStampedModel,
)


from products.models import (
    ProductVariant,
)

from .preinvoice import (
    PreInvoice,
)

from .snapshot import (
    ProductSnapshot,
)

# =========================================================
# PreInvoice Item
# =========================================================


class PreInvoiceItem(
    TimeStampedModel,
):

    preinvoice = models.ForeignKey(
        PreInvoice,
        verbose_name="پیش‌فاکتور",
        on_delete=models.CASCADE,
        related_name="items",
    )

    variant = models.ForeignKey(
        ProductVariant,
        verbose_name="تنوع محصول",
        on_delete=models.PROTECT,
        related_name="preinvoice_items",
    )

    # =====================================================
    # Snapshots
    # =====================================================

    product_snapshot = models.ForeignKey(
        ProductSnapshot,
        verbose_name="اسنپ‌شات محصول",
        on_delete=models.PROTECT,
        related_name="preinvoiceitems",
    )

    # =====================================================
    # Financial Snapshot
    # =====================================================

    quantity = models.PositiveIntegerField(
        verbose_name="تعداد",
    )

    unit_price = models.DecimalField(
        verbose_name="قیمت واحد",
        max_digits=18,
        decimal_places=0,
    )

    discount_amount = models.DecimalField(
        verbose_name="مبلغ تخفیف",
        max_digits=18,
        decimal_places=0,
        default=0,
    )

    total_price = models.DecimalField(
        verbose_name="قیمت کل",
        max_digits=18,
        decimal_places=0,
    )

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"{self.product_snapshot.product_name} - "
            f"{self.product_snapshot.variant_sku}"
        )

    class Meta:

        verbose_name = (
            "آیتم پیش‌فاکتور"
        )

        verbose_name_plural = (
            "آیتم‌های پیش‌فاکتور"
        )

        ordering = (
            "id",
        )
