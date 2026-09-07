from decimal import (
    Decimal,
)

from django.db import (
    transaction,
)

from common.utils.logger import (
    log_orders,
)

from ..enums import (
    OrderStatus,
    PreInvoiceStatus,
)

from payment.enums import (
    PaymentConfirmationType,
)

from ..models import (
    Order,
)

from .checkout import (
    CheckoutService,
)

from .inventory import (
    InventoryService,
)

from .preinvoice import (
    PreInvoiceService,
)

from .. import (
    custom_exceptions,
)

from cart.services.cart import (
    CartService,
)

from discounts.services.checkout import (
    CheckoutDiscountService,
)

from .state_machines import (
    OrderStateMachine,
)


class OrderCreationService:

    # =====================================================
    # Private Helpers
    # =====================================================

    @staticmethod
    def _decimal_to_string(
        value,
    ):

        value = Decimal(
            value
        )

        value = value.quantize(
            Decimal("0.01")
        )

        result = format(
            value,
            "f",
        )

        if "." in result:

            result = (
                result
                .rstrip("0")
                .rstrip(".")
            )

        return result

    # =====================================================
    # Calculate Discount Percent
    # =====================================================

    @classmethod
    def _calculate_discount_percent(
        cls,
        original_total,
        final_total,
    ):

        if original_total <= Decimal("0"):

            return Decimal("0")

        discount_percent = (
            (
                original_total
                - final_total
            )
            / original_total
        ) * Decimal("100")

        return round(
            discount_percent,
            2,
        )

    # =====================================================
    # Build Pricing Item
    # =====================================================

    @classmethod
    def _build_pricing_item(
        cls,
        item,
        variant,
        quantity=None,
    ):

        if quantity is None:

            quantity = item.quantity

        unit_price = (
            variant.price
        )

        unit_final_price = (
            variant.final_price
        )

        unit_discount = max(
            (
                unit_price
                - unit_final_price
            ),
            Decimal("0"),
        )

        if unit_price > Decimal("0"):

            unit_discount_percent = (
                unit_discount
                / unit_price
            ) * Decimal("100")

            unit_discount_percent = round(
                unit_discount_percent,
                2,
            )

        else:

            unit_discount_percent = (
                Decimal("0")
            )

        original_total = (
            unit_price
            * quantity
        )

        discount_amount = (
            unit_discount
            * quantity
        )

        final_total = (
            unit_final_price
            * quantity
        )

        return {
            "variant_id": variant.id,
            "quantity": quantity,
            "unit_price": (
                cls._decimal_to_string(
                    unit_price
                )
            ),
            "unit_final_price": (
                cls._decimal_to_string(
                    unit_final_price
                )
            ),
            "unit_discount": (
                cls._decimal_to_string(
                    unit_discount
                )
            ),
            "unit_discount_percent": (
                cls._decimal_to_string(
                    unit_discount_percent
                )
            ),
            "original_total": (
                cls._decimal_to_string(
                    original_total
                )
            ),
            "discount_amount": (
                cls._decimal_to_string(
                    discount_amount
                )
            ),
            "final_total": (
                cls._decimal_to_string(
                    final_total
                )
            ),
        }

    # =====================================================
    # Calculate Current Pricing
    # =====================================================

    @classmethod
    def _calculate_pricing(
        cls,
        order,
        quantity_overrides=None,
    ):

        if quantity_overrides is None:

            quantity_overrides = {}

        items = (
            order.items
            .select_related(
                "variant",
            )
        )

        pricing_items = []

        calculated_subtotal = (
            Decimal("0")
        )

        items_discount_amount = (
            Decimal("0")
        )

        for item in items:

            variant = (
                InventoryService
                .get_locked_variant(
                    variant_id=(
                        item.variant_id
                    ),
                )
            )

            quantity = (
                quantity_overrides.get(
                    item.variant_id,
                    item.quantity,
                )
            )

            pricing_item = (
                cls._build_pricing_item(
                    item=item,
                    variant=variant,
                    quantity=quantity,
                )
            )

            pricing_items.append(
                pricing_item
            )

            calculated_subtotal += (
                variant.final_price
                * quantity
            )

            items_discount_amount += max(
                (
                    variant.price
                    - variant.final_price
                ),
                Decimal("0"),
            ) * quantity

        original_total = (
            calculated_subtotal
            + items_discount_amount
        )

        personal_discount_amount = (
            Decimal("0")
        )

        if order.discount_code:

            discount_result = (
                CheckoutDiscountService.apply(
                    subtotal=(
                        calculated_subtotal
                    ),
                    code=order.discount_code,
                    user=order.user,
                    is_recheck=True,
                )
            )

            personal_discount_amount = (
                discount_result.get(
                    "personal_discount_amount",
                    Decimal("0"),
                )
            )

            personal_discount_amount = max(
                personal_discount_amount,
                Decimal("0"),
            )

            personal_discount_amount = min(
                personal_discount_amount,
                calculated_subtotal,
            )

        final_total = max(
            (
                calculated_subtotal
                - personal_discount_amount
            ),
            Decimal("0"),
        )

        total_discount_amount = (
            items_discount_amount
            + personal_discount_amount
        )

        discount_percent = (
            cls._calculate_discount_percent(
                original_total=original_total,
                final_total=final_total,
            )
        )

        return {
            "items": pricing_items,
            "summary": {
                "original_total": (
                    cls._decimal_to_string(
                        original_total
                    )
                ),
                "items_discount_amount": (
                    cls._decimal_to_string(
                        items_discount_amount
                    )
                ),
                "personal_discount_amount": (
                    cls._decimal_to_string(
                        personal_discount_amount
                    )
                ),
                "total_discount_amount": (
                    cls._decimal_to_string(
                        total_discount_amount
                    )
                ),
                "discount_percent": (
                    cls._decimal_to_string(
                        discount_percent
                    )
                ),
                "final_total": (
                    cls._decimal_to_string(
                        final_total
                    )
                ),
            },
        }

    # =====================================================
    # Detect Price Changes
    # =====================================================

    @classmethod
    def _has_price_changed(
        cls,
        order,
    ):

        for item in (
            order.items
            .select_related(
                "variant",
            )
        ):

            variant = (
                InventoryService
                .get_locked_variant(
                    variant_id=(
                        item.variant_id
                    ),
                )
            )

            current_unit_price = (
                variant.price
            )

            current_unit_discount = max(
                (
                    variant.price
                    - variant.final_price
                ),
                Decimal("0"),
            )

            stored_unit_discount = (
                Decimal("0")
            )

            if item.quantity > 0:

                stored_unit_discount = (
                    item.discount_amount
                    / item.quantity
                )

            if (
                item.unit_price
                != current_unit_price
            ):

                return True

            if (
                stored_unit_discount
                != current_unit_discount
            ):

                return True

        current_pricing = (
            cls._calculate_pricing(
                order=order,
            )
        )

        current_personal_discount = (
            Decimal(
                current_pricing[
                    "summary"
                ][
                    "personal_discount_amount"
                ]
            )
        )

        stored_personal_discount = (
            order.personal_discount_amount
            or Decimal("0")
        )

        if (
            stored_personal_discount
            != current_personal_discount
        ):

            return True

        current_final_total = (
            Decimal(
                current_pricing[
                    "summary"
                ][
                    "final_total"
                ]
            )
        )

        stored_total = (
            order.total
            or Decimal("0")
        )

        if (
            stored_total
            != current_final_total
        ):

            return True

        return False

    # =====================================================
    # Get Confirmation Type
    # =====================================================

    @staticmethod
    def _get_confirmation_type(
        inventory_changed,
        price_changed,
    ):

        if (
            inventory_changed
            and price_changed
        ):

            return (
                PaymentConfirmationType
                .INVENTORY_AND_PRICE_CHANGED
            )

        if inventory_changed:

            return (
                PaymentConfirmationType
                .INVENTORY_CHANGED
            )

        if price_changed:

            return (
                PaymentConfirmationType
                .PRICE_CHANGED
            )

        return None

    # =====================================================
    # Build Confirmation Quantities
    # =====================================================

    @classmethod
    def _build_confirmation_quantities(
        cls,
        order,
        shortages,
    ):

        quantity_overrides = {}

        for shortage in shortages:

            variant_id = (
                shortage["variant_id"]
            )

            available_quantity = (
                shortage["available_quantity"]
            )

            quantity_overrides[
                variant_id
            ] = available_quantity

        return quantity_overrides

    # =====================================================
    # Apply Pricing To Order
    # =====================================================

    @classmethod
    def _apply_pricing_to_order(
        cls,
        order,
    ):

        pricing = (
            cls._calculate_pricing(
                order=order,
            )
        )

        summary = (
            pricing["summary"]
        )

        old_total = (
            order.total
            or Decimal("0")
        )

        for item in list(
            order.items
            .select_related(
                "variant",
            )
        ):

            variant = (
                InventoryService
                .get_locked_variant(
                    variant_id=(
                        item.variant_id
                    ),
                )
            )

            unit_price = (
                variant.price
            )

            unit_discount = max(
                (
                    variant.price
                    - variant.final_price
                ),
                Decimal("0"),
            )

            item.unit_price = (
                unit_price
            )

            item.discount_amount = (
                unit_discount
                * item.quantity
            )

            item.total_price = (
                variant.final_price
                * item.quantity
            )

            item.save(
                update_fields=[
                    "unit_price",
                    "discount_amount",
                    "total_price",
                    "updated_date",
                ],
            )

        calculated_subtotal = (
            Decimal("0")
        )

        items_discount_amount = (
            Decimal("0")
        )

        for item in order.items.all():

            calculated_subtotal += (
                item.total_price
            )

            items_discount_amount += (
                item.discount_amount
            )

        original_total = (
            calculated_subtotal
            + items_discount_amount
        )

        personal_discount_amount = (
            Decimal(
                summary[
                    "personal_discount_amount"
                ]
            )
        )

        total_discount_amount = (
            items_discount_amount
            + personal_discount_amount
        )

        final_total = max(
            (
                calculated_subtotal
                - personal_discount_amount
            ),
            Decimal("0"),
        )

        discount_percent = (
            cls._calculate_discount_percent(
                original_total=original_total,
                final_total=final_total,
            )
        )

        order.subtotal = (
            calculated_subtotal
        )

        order.original_total = (
            original_total
        )

        order.items_discount_amount = (
            items_discount_amount
        )

        order.personal_discount_amount = (
            personal_discount_amount
        )

        order.discount_amount = (
            total_discount_amount
        )

        order.discount_percent = (
            discount_percent
        )

        order.total = (
            final_total
        )

        order.save(
            update_fields=[
                "subtotal",
                "original_total",
                "items_discount_amount",
                "personal_discount_amount",
                "discount_amount",
                "discount_percent",
                "total",
                "updated_date",
            ],
        )

        if old_total != final_total:

            log_orders(
                event="ORDER_TOTAL_UPDATED_BEFORE_PAYMENT",
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "total": {
                        "old": str(old_total),
                        "new": str(final_total),
                    },
                },
            )

        return (
            cls._calculate_pricing(
                order=order,
            )
        )

    # =====================================================
    # Create Order From PreInvoice
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_order_from_pre_invoice(
        cls,
        pre_invoice_id,
        user,
    ):

        pre_invoice = (
            PreInvoiceService
            .get_pre_invoice_by_id(
                pre_invoice_id=pre_invoice_id,
                user=user,
            )
        )

        if pre_invoice.status != PreInvoiceStatus.PENDING:

            raise (
                custom_exceptions
                .InvalidPreInvoiceStateException(
                    detail=(
                        "این پیش‌فاکتور در وضعیت "
                        "مناسب برای تایید نیست."
                    ),
                )
            )

        order = (
            CheckoutService
            .create_order(
                pre_invoice=pre_invoice,
            )
        )

        PreInvoiceService.convert_pre_invoice(
            pre_invoice_id=pre_invoice.id,
        )

        CartService.clear_cart(
            user=pre_invoice.user,
        )

        if pre_invoice.discount_code:

            CheckoutDiscountService.use_discount_code(
                code=pre_invoice.discount_code
            )

        log_orders(
            event="ORDER_CREATED_FROM_PREINVOICE",
            object_id=order.pk,
            object_repr=str(order),
            changes={
                "status": {
                    "old": None,
                    "new": str(
                        OrderStatus.PENDING
                    ),
                },
                "pre_invoice_id": {
                    "old": None,
                    "new": pre_invoice.pk,
                },
            },
        )

        return order

    # =====================================================
    # Validate And Adjust Order Before Payment
    # =====================================================

    @classmethod
    @transaction.atomic
    def validate_and_adjust_for_payment(
        cls,
        order_id,
        allow_partial=False,
        accepted_quantities=None,
        confirm_changes=False,
    ):

        # -------------------------------------------------
        # 1. Lock Order
        # -------------------------------------------------

        order = (
            Order.objects
            .select_for_update()
            .filter(
                pk=order_id,
            )
            .first()
        )

        if not order:

            raise (
                custom_exceptions
                .OrderNotFoundException()
            )

        # -------------------------------------------------
        # 2. Validate Order State
        # -------------------------------------------------

        if order.status != OrderStatus.PENDING:

            raise (
                custom_exceptions
                .InvalidOrderStateException(
                    detail=(
                        "امکان پرداخت برای این سفارش "
                        "در وضعیت فعلی وجود ندارد."
                    ),
                )
            )

        # -------------------------------------------------
        # 3. Prepare Accepted Quantities
        # -------------------------------------------------

        if accepted_quantities is None:

            accepted_quantities = {}

        # -------------------------------------------------
        # 4. Apply Explicitly Accepted Quantities
        # -------------------------------------------------

        if (
            allow_partial
            and confirm_changes
        ):

            for item in list(
                order.items.all()
            ):

                accepted_quantity = (
                    accepted_quantities.get(
                        str(item.variant_id),
                        accepted_quantities.get(
                            item.variant_id,
                            None,
                        ),
                    )
                )

                if accepted_quantity is None:

                    continue

                if accepted_quantity < 0:

                    raise (
                        custom_exceptions
                        .InventoryException(
                            detail=(
                                f"تعداد تاییدشده برای "
                                f"{item.variant} "
                                f"نمی‌تواند منفی باشد."
                            ),
                        )
                    )

                old_quantity = (
                    item.quantity
                )

                item.quantity = (
                    accepted_quantity
                )

                item.save(
                    update_fields=[
                        "quantity",
                        "updated_date",
                    ],
                )

                if (
                    old_quantity
                    != accepted_quantity
                ):

                    log_orders(
                        event="ORDER_ITEM_QUANTITY_UPDATED",
                        object_id=item.pk,
                        object_repr=str(item),
                        changes={
                            "quantity": {
                                "old": old_quantity,
                                "new": accepted_quantity,
                            },
                        },
                    )

        # -------------------------------------------------
        # 5. Remove Zero Quantities
        # -------------------------------------------------

        zero_quantity_items = (
            order.items
            .filter(
                quantity__lte=0,
            )
        )

        zero_quantity_count = (
            zero_quantity_items.count()
        )

        zero_quantity_items.delete()

        if zero_quantity_count:

            log_orders(
                event="ORDER_ZERO_QUANTITY_ITEMS_REMOVED",
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "removed_item_count": {
                        "old": 0,
                        "new": zero_quantity_count,
                    },
                },
            )

        # -------------------------------------------------
        # 6. Make Sure Order Has Items
        # -------------------------------------------------

        if not order.items.exists():

            OrderStateMachine.transition(
                order_id=order.id,
                target_status=(
                    OrderStatus.CANCELLED
                ),
            )

            log_orders(
                event="ORDER_CANCELLED_NO_PURCHASABLE_ITEMS",
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "status": {
                        "old": str(
                            OrderStatus.PENDING
                        ),
                        "new": str(
                            OrderStatus.CANCELLED
                        ),
                    },
                },
            )

            raise (
                custom_exceptions
                .OrderValidationException(
                    detail=(
                        "هیچ‌یک از کالاهای سفارش "
                        "دارای تعداد قابل خرید نیستند. "
                        "سفارش لغو شد."
                    ),
                )
            )

        # -------------------------------------------------
        # 7. Lock + Check Current Inventory
        #
        # Exclude own order reservations to prevent
        # false inventory shortage errors for 24h reservations.
        # -------------------------------------------------

        shortages = []

        for item in list(
            order.items.select_related(
                "variant",
            )
        ):

            variant = (
                InventoryService
                .get_locked_variant(
                    variant_id=item.variant_id,
                )
            )

            available = (
                InventoryService
                .get_available_quantity(
                    variant=variant,
                    exclude_order=order,
                )
            )

            if available < item.quantity:

                shortages.append(
                    {
                        "variant_id": variant.id,
                        "variant_name": str(
                            variant
                        ),
                        "requested_quantity": (
                            item.quantity
                        ),
                        "available_quantity": (
                            available
                        ),
                    }
                )

        # -------------------------------------------------
        # 8. Build Pricing Preview
        # -------------------------------------------------

        pricing_quantity_overrides = (
            cls._build_confirmation_quantities(
                order=order,
                shortages=shortages,
            )
        )

        pricing = (
            cls._calculate_pricing(
                order=order,
                quantity_overrides=(
                    pricing_quantity_overrides
                ),
            )
        )

        # -------------------------------------------------
        # 9. Detect Price Changes
        # -------------------------------------------------

        price_changed = (
            cls._has_price_changed(
                order=order,
            )
        )

        inventory_changed = bool(
            shortages
        )

        confirmation_type = (
            cls._get_confirmation_type(
                inventory_changed=(
                    inventory_changed
                ),
                price_changed=(
                    price_changed
                ),
            )
        )

        # -------------------------------------------------
        # 10. Confirmation Required
        # -------------------------------------------------

        if confirmation_type:

            if not confirm_changes:

                log_orders(
                    event="ORDER_PAYMENT_CONFIRMATION_REQUIRED",
                    object_id=order.pk,
                    object_repr=str(order),
                    changes={
                        "confirmation_type": {
                            "old": None,
                            "new": str(
                                confirmation_type
                            ),
                        },
                        "inventory_changed": {
                            "old": False,
                            "new": inventory_changed,
                        },
                        "price_changed": {
                            "old": False,
                            "new": price_changed,
                        },
                    },
                )

                return {
                    "is_valid": False,
                    "requires_confirmation": True,
                    "confirmation_type": (
                        confirmation_type
                    ),
                    "message": (
                        "اطلاعات سفارش تغییر کرده است "
                        "و نیاز به تایید شما دارد."
                    ),
                    "shortages": shortages,
                    "pricing": pricing,
                    "order": order,
                }

            if inventory_changed:

                return {
                    "is_valid": False,
                    "requires_confirmation": True,
                    "confirmation_type": (
                        confirmation_type
                    ),
                    "message": (
                        "اطلاعات موجودی سفارش "
                        "دوباره تغییر کرده است."
                    ),
                    "shortages": shortages,
                    "pricing": pricing,
                    "order": order,
                }

        # -------------------------------------------------
        # 11. Apply Current Pricing
        # -------------------------------------------------

        pricing = (
            cls._apply_pricing_to_order(
                order=order,
            )
        )

        # -------------------------------------------------
        # 12. Final Inventory Safety Check
        # -------------------------------------------------

        final_shortages = []

        for item in list(
            order.items.select_related(
                "variant",
            )
        ):

            variant = (
                InventoryService
                .get_locked_variant(
                    variant_id=item.variant_id,
                )
            )

            available = (
                InventoryService
                .get_available_quantity(
                    variant=variant,
                    exclude_order=order,
                )
            )

            if available < item.quantity:

                final_shortages.append(
                    {
                        "variant_id": variant.id,
                        "variant_name": str(
                            variant
                        ),
                        "requested_quantity": (
                            item.quantity
                        ),
                        "available_quantity": (
                            available
                        ),
                    }
                )

        # -------------------------------------------------
        # 13. Final Inventory Confirmation
        # -------------------------------------------------

        if final_shortages:

            final_quantity_overrides = (
                cls._build_confirmation_quantities(
                    order=order,
                    shortages=final_shortages,
                )
            )

            final_pricing = (
                cls._calculate_pricing(
                    order=order,
                    quantity_overrides=(
                        final_quantity_overrides
                    ),
                )
            )

            log_orders(
                event="ORDER_INVENTORY_CHANGED_BEFORE_PAYMENT",
                object_id=order.pk,
                object_repr=str(order),
                changes={
                    "shortage_count": {
                        "old": 0,
                        "new": len(
                            final_shortages
                        ),
                    },
                },
            )

            return {
                "is_valid": False,
                "requires_confirmation": True,
                "confirmation_type": (
                    PaymentConfirmationType
                    .INVENTORY_CHANGED
                ),
                "message": (
                    "موجودی برخی از کالاهای "
                    "سفارش دوباره تغییر کرده است."
                ),
                "shortages": final_shortages,
                "pricing": final_pricing,
                "order": order,
            }

        # -------------------------------------------------
        # 14. Return
        # -------------------------------------------------

        return {
            "is_valid": True,
            "requires_confirmation": False,
            "confirmation_type": None,
            "message": (
                "سفارش برای پرداخت آماده است."
            ),
            "shortages": [],
            "pricing": pricing,
            "order": order,
        }
