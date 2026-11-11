from decimal import (
    Decimal,
)

from django.utils import (
    timezone,
)

from django.db import (
    transaction,
)

from django.conf import (
    settings,
)

from django.db.models import (
    Count,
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
        logger=None,
        log_context=None,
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

            old_price = variant.final_price

            variant.final_price = (
                new_final_price
            )

            if logger:

                logger(
                    event="PRODUCT_VARIANT_PRICE_CHANGED",
                    object_id=variant.pk,
                    object_repr=str(variant),
                    changes={
                        "final_price": {
                            "old": str(old_price),
                            "new": str(new_final_price),
                        }
                    },
                    **(log_context or {}),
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
        logger=None,
        log_context=None,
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
                logger=logger,
                log_context=log_context,
            )

    # =====================================================
    # Sync Products
    # =====================================================

    @classmethod
    def sync_products(
        cls,
        products,
        now=None,
        logger=None,
        log_context=None,
    ):

        if now is None:

            now = timezone.now()

        for product in products:

            cls.sync_product(
                product=product,
                now=now,
                logger=logger,
                log_context=log_context,
            )

    # =====================================================
    # Sync Products With Strategy
    # =====================================================

    @classmethod
    def sync_products_with_strategy(
        cls,
        products,
        logger=None,
        log_context=None,
    ):

        variants_count = (
            products
            .aggregate(
                count=Count("variants")
            )
            ["count"]
        )

        product_ids = list(
            products.values_list(
                "id",
                flat=True,
            )
        )

        if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

            from ..tasks import sync_products_discount

            transaction.on_commit(
                lambda:
                sync_products_discount.delay(
                    product_ids
                )
            )

            return

        cls.sync_products(
            products=products,
            logger=logger,
            log_context=log_context
        )

    # =====================================================
    # Remove Discount
    # =====================================================

    @staticmethod
    def remove_from_product(
        product,
        logger=None,
        log_context=None,
    ):

        product.automatic_discount.deactivate()

        for variant in product.variants.all():

            if (
                variant.final_price
                != variant.price
            ):

                old_price = variant.final_price

                if logger:

                    logger(
                        event="AUTOMATIC_DISCOUNT_REMOVED",
                        object_id=variant.pk,
                        object_repr=str(variant),
                        changes={
                            "final_price": {
                                "old": str(old_price),
                                "new": str(variant.price),
                            }
                        },
                        **(log_context or {}),
                    )

                variant.final_price = variant.price

                variant.save(
                    update_fields=[
                        "final_price",
                    ]
                )

    # =====================================================
    # Remove Discounts
    # =====================================================

    @staticmethod
    def remove_from_products(
        products,
        logger=None,
        log_context=None,
    ):
        for product in products:

            AutomaticDiscountService.remove_from_product(
                product,
                logger=logger,
                log_context=log_context,
            )

    # =====================================================
    # Remove Products Price With Strategy
    # =====================================================

    @classmethod
    def remove_from_products_with_strategy(
        cls,
        products,
        logger=None,
        log_context=None,
    ):

        variants_count = (
            products
            .aggregate(
                count=Count("variants")
            )
            ["count"]
        )

        product_ids = list(
            products.values_list(
                "id",
                flat=True,
            )
        )

        if variants_count > settings.AUTOMATIC_DISCOUNT_CELERY_THRESHOLD:

            from ..tasks import refresh_products_price

            transaction.on_commit(
                lambda:
                refresh_products_price.delay(
                    product_ids
                )
            )

            return

        cls.remove_from_products(
            products=products,
            logger=logger,
            log_context=log_context,
        )

    # =====================================================
    #  Calculate Final Price
    # =====================================================

    @classmethod
    def calculate_variant_final_price(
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

            new_final_price = cls.calculate_discount(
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

        return new_final_price
