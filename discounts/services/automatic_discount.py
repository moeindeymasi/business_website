from decimal import (
    Decimal,
)

from django.db.models import (
    F,
)

from django.utils import (
    timezone,
)


class AutomaticDiscountService:

    # =====================================================
    # Calculate Discount
    # =====================================================

    @staticmethod
    def calculate_discount(
        price,
        discount_percent,
        discount_max_amount=None,
        variant_max_amount=None,
    ):

        price = Decimal(
            price
        )

        discount_percent = Decimal(
            discount_percent
        )

        discount_amount = (
            price
            * discount_percent
            / Decimal("100")
        )

        if (
            discount_max_amount is not None
        ):

            discount_amount = min(
                discount_amount,
                Decimal(
                    discount_max_amount
                ),
            )

        if (
            variant_max_amount is not None
        ):

            discount_amount = min(
                discount_amount,
                Decimal(
                    variant_max_amount
                ),
            )

        final_price = (
            price
            - discount_amount
        )

        return max(
            final_price,
            Decimal("0"),
        )

    # =====================================================
    # Check Active
    # =====================================================

    @staticmethod
    def is_discount_active(
        discount,
        now=None,
    ):

        if now is None:

            now = timezone.now()

        return (
            discount.is_active
            and discount.start <= now
            and now < discount.end
        )

    # =====================================================
    # Sync Variant
    # =====================================================

    @classmethod
    def sync_variant(
        cls,
        variant,
        now=None,
    ):

        if now is None:

            now = timezone.now()

        product = (
            variant.product
        )

        discount = (
            product.automatic_discount
        )

        if not discount:

            new_final_price = (
                variant.price
            )

        elif not cls.is_discount_active(
            discount,
            now=now,
        ):

            new_final_price = (
                variant.price
            )

        else:

            new_final_price = (
                cls.calculate_discount(
                    price=variant.price,
                    discount_percent=(
                        discount.discount_percent
                    ),
                    discount_max_amount=(
                        discount.max_discount_amount
                    ),
                    variant_max_amount=(
                        variant.max_discount_amount
                    ),
                )
            )

        if (
            variant.final_price
            != new_final_price
        ):

            variant.final_price = (
                new_final_price
            )

            variant.save(
                update_fields=[
                    "final_price",
                ]
            )

        return variant

    # =====================================================
    # Sync Product
    # =====================================================

    @classmethod
    def sync_product(
        cls,
        product,
        now=None,
    ):

        if now is None:

            now = timezone.now()

        variants = (
            product.variants.all()
        )

        for variant in variants:

            cls.sync_variant(
                variant=variant,
                now=now,
            )

    # =====================================================
    # Sync Products
    # =====================================================

    @classmethod
    def sync_products(
        cls,
        products,
        now=None,
    ):

        if now is None:

            now = timezone.now()

        for product in products:

            cls.sync_product(
                product=product,
                now=now,
            )

    # =====================================================
    # Remove Discount
    # =====================================================

    @staticmethod
    def remove_from_product(
        product,
    ):

        (
            product.variants
            .exclude(
                final_price=F(
                    "price"
                )
            )
            .update(
                final_price=F(
                    "price"
                )
            )
        )

    @staticmethod
    def remove_from_products(
        products,
    ):
        for product in products:

            AutomaticDiscountService.remove_from_product(
                product
            )
