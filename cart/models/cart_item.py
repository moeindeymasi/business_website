from django.db import (
    models,
)


from products.models.product_relations import (
    ProductVariant,
)

from common.models import (
    TimeStampedModel,
)

from .cart import (
    Cart,
)


# =========================================================
# Cart Item
# =========================================================

class CartItem(
    TimeStampedModel,
):

    cart = models.ForeignKey(
        Cart,
        verbose_name="سبد خرید",
        on_delete=models.CASCADE,
        related_name="items",
    )

    variant = models.ForeignKey(
        ProductVariant,
        verbose_name="تنوع محصول",
        on_delete=models.PROTECT,
        related_name="cart_items",
    )

    quantity = models.PositiveIntegerField(
        verbose_name="تعداد",
        default=1,
    )

    class Meta:

        verbose_name = (
            "آیتم سبد خرید"
        )

        verbose_name_plural = (
            "آیتم‌های سبد خرید"
        )

        ordering = (
            "-created_date",
        )

        constraints = [

            models.UniqueConstraint(
                fields=[
                    "cart",
                    "variant",
                ],
                name=(
                    "unique_cart_variant"
                ),
            ),

        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"{self.variant} - {self.quantity}"
        )
