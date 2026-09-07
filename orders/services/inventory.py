from django.db import (
    transaction,
)

from django.db.models import (
    Sum,
)

from django.utils import (
    timezone,
)

from common.utils.logger import (
    log_orders,
)

from products.models import (
    ProductVariant,
)

from ..enums import (
    ReservationStatus,
)

from ..models import (
    Reservation,
)

from .. import (
    custom_exceptions,
)


class InventoryService:

    # =====================================================
    # Get Reserved Quantity
    # =====================================================

    @staticmethod
    def get_reserved_quantity(
        variant_id,
        exclude_order=None,
    ):

        now = timezone.now()

        query = Reservation.objects.filter(
            variant_id=variant_id,
            status=ReservationStatus.ACTIVE,
            expires_date__gt=now,
        )

        # -------------------------------------------------
        # Exclude own order reservations if specified
        # -------------------------------------------------

        if exclude_order:

            query = query.exclude(
                order=exclude_order
            )

        reserved = (
            query
            .aggregate(
                total=Sum(
                    "quantity",
                ),
            )
            ["total"]
            or 0
        )

        return reserved

    # =====================================================
    # Available Stock
    # =====================================================

    @classmethod
    def get_available_quantity(
        cls,
        variant,
        exclude_order=None,
    ):

        reserved_quantity = cls.get_reserved_quantity(
            variant.pk,
            exclude_order=exclude_order,
        )

        return max(
            variant.stock - reserved_quantity,
            0,
        )

    # =====================================================
    # Lock and Get Variant
    # =====================================================

    @staticmethod
    def get_locked_variant(
        variant_id,
    ):

        variant = (
            ProductVariant.objects
            .select_for_update()
            .filter(
                pk=variant_id,
            )
            .first()
        )

        if not variant:

            raise custom_exceptions.InventoryException(
                detail="تنوع کالای مورد نظر یافت نشد.",
            )

        return variant

    # =====================================================
    # Resolve Quantity
    # =====================================================

    @classmethod
    def resolve_quantity(
        cls,
        variant,
        requested_quantity,
        allow_partial=False,
        exclude_order=None,
    ):

        available_quantity = cls.get_available_quantity(
            variant,
            exclude_order=exclude_order,
        )

        if requested_quantity <= available_quantity:

            return {
                "variant_id": variant.pk,
                "requested_quantity": requested_quantity,
                "available_quantity": available_quantity,
                "final_quantity": requested_quantity,
                "is_fully_available": True,
                "is_partial": False,
            }

        if not allow_partial or available_quantity <= 0:

            return {
                "variant_id": variant.pk,
                "requested_quantity": requested_quantity,
                "available_quantity": available_quantity,
                "final_quantity": 0,
                "is_fully_available": False,
                "is_partial": available_quantity > 0,
            }

        return {
            "variant_id": variant.pk,
            "requested_quantity": requested_quantity,
            "available_quantity": available_quantity,
            "final_quantity": available_quantity,
            "is_fully_available": False,
            "is_partial": True,
        }

    # =====================================================
    # Check Variant
    # =====================================================

    @classmethod
    def check_variant(
        cls,
        variant,
        requested_quantity,
        exclude_order=None,
    ):

        available_quantity = cls.get_available_quantity(
            variant,
            exclude_order=exclude_order,
        )

        return {
            "variant": variant,
            "variant_id": variant.pk,
            "requested_quantity": requested_quantity,
            "available_quantity": available_quantity,
            "is_fully_available": (
                requested_quantity
                <= available_quantity
            ),
        }

    # =====================================================
    # Check Cart Availability
    # =====================================================

    @classmethod
    def check_cart(
        cls,
        cart,
    ):

        items = cart.items.select_related(
            "variant",
            "variant__product",
        )

        results = []

        shortages = []

        for item in items:

            result = cls.check_variant(
                variant=item.variant,
                requested_quantity=item.quantity,
            )

            results.append(
                result,
            )

            if not result[
                "is_fully_available"
            ]:

                shortages.append(
                    result,
                )

        if shortages:

            log_orders(
                event="INVENTORY_SHORTAGE_DETECTED",
                user=cart.user,
                changes={
                    "shortages_count": {
                        "old": None,
                        "new": len(shortages),
                    }
                },
            )

        return {
            "all_available": len(shortages) == 0,
            "items": results,
            "shortages": shortages,
        }

    # =====================================================
    # Resolve Cart Quantities
    # =====================================================

    @classmethod
    def resolve_cart_quantities(
        cls,
        cart,
        quantities=None,
        allow_partial=False,
    ):

        if quantities is not None:

            quantities = {
                int(variant_id): quantity
                for variant_id, quantity
                in quantities.items()
            }

        items = cart.items.select_related(
            "variant",
            "variant__product",
        )

        resolved_quantities = {}

        shortages = []

        for item in items:

            requested_quantity = item.quantity

            if quantities is not None:

                requested_quantity = quantities.get(
                    item.variant_id,
                    item.quantity,
                )

            result = cls.resolve_quantity(
                variant=item.variant,
                requested_quantity=requested_quantity,
                allow_partial=allow_partial,
            )

            resolved_quantities[
                item.variant_id
            ] = result[
                "final_quantity"
            ]

            if not result[
                "is_fully_available"
            ]:

                shortages.append(
                    result,
                )

        if shortages:

            log_orders(
                event="INVENTORY_QUANTITY_RESOLUTION_FAILED",
                user=cart.user,
                changes={
                    "shortages_count": {
                        "old": None,
                        "new": len(shortages),
                    }
                },
            )

        return {
            "all_available": len(shortages) == 0,
            "quantities": resolved_quantities,
            "shortages": shortages,
        }
