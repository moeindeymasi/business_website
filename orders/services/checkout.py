from django.db import (
    transaction,
)

from cart.services.cart import (
    CartService,
)

from discounts.services.checkout import (
    CheckoutDiscountService,
)

from ..models.snapshot import (
    ShippingMethod,
)

from ..models.order import (
    Order,
)

from ..models.order_item import (
    OrderItem,
)

from ..models.availability import (
    AvailabilityRequest,
)

from .snapshot import (
    SnapshotService,
)

from .pricing import (
    CheckoutPricingService,
)

from .inventory import (
    InventoryService,
)

from .preinvoice import (
    PreInvoiceService,
)

from .reservation import (
    ReservationService,
)

from orders import (
    custom_exceptions,
)

from decimal import (
    Decimal,
)

from ..enums import (
    OrderStatus,
)


class CheckoutService:

    # =====================================================
    # Cart
    # =====================================================

    @staticmethod
    def get_cart(
        user,
    ):

        return CartService.get_user_cart(
            user=user,
        )

    # =====================================================
    # Validate Cart
    # =====================================================

    @staticmethod
    def validate_cart(
        cart,
    ):

        if not cart.items.exists():

            raise (
                custom_exceptions
                .EmptyCartException()
            )

    # =====================================================
    # Shipping
    # =====================================================

    @staticmethod
    def resolve_shipping_method(
        shipping_method_id,
    ):

        shipping_method = (
            ShippingMethod.objects
            .filter(
                pk=shipping_method_id,
                is_active=True,
            )
            .first()
        )

        if not shipping_method:

            raise (
                custom_exceptions
                .InvalidShippingMethodException()
            )

        return shipping_method

    # =====================================================
    # Check Inventory
    # =====================================================

    @staticmethod
    def check_inventory(
        cart,
    ):

        return (
            InventoryService
            .check_cart(
                cart=cart,
            )
        )

    # =====================================================
    # Resolve Confirmed Quantities
    # =====================================================

    @staticmethod
    def resolve_confirmed_quantities(
        cart,
        accepted_quantities,
    ):

        inventory_result = (
            InventoryService
            .resolve_cart_quantities(
                cart=cart,
                quantities=(
                    accepted_quantities
                ),
            )
        )

        if not inventory_result[
            "all_available"
        ]:

            return {
                "requires_confirmation": True,
                "shortages": (
                    inventory_result[
                        "shortages"
                    ]
                ),
            }

        return {
            "requires_confirmation": False,
            "quantities": (
                inventory_result[
                    "quantities"
                ]
            ),
        }

    # =====================================================
    # Create PreInvoice
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_preinvoice(
        cls,
        user,
        shipping_method_id,
        address_data,
        discount_code=None,
        accepted=False,
        accepted_quantities=None,
    ):

        # ---------------------------------------------
        # Cart Validation
        # ---------------------------------------------

        cart = cls.get_cart(
            user=user,
        )

        cls.validate_cart(
            cart=cart,
        )

        # ---------------------------------------------
        # Inventory Check
        # ---------------------------------------------

        inventory_result = (
            cls.check_inventory(
                cart=cart,
            )
        )

        # ---------------------------------------------
        # Normal Checkout
        # ---------------------------------------------

        if inventory_result[
            "all_available"
        ]:

            quantities = {}

            for item in (
                cart.items.all()
            ):

                quantities[
                    item.variant_id
                ] = item.quantity

        # ---------------------------------------------
        # Shortage Handling
        # ---------------------------------------------

        else:

            if not accepted or not accepted_quantities:

                return {
                    "requires_confirmation": True,
                    "shortages": (
                        inventory_result[
                            "shortages"
                        ]
                    ),
                    "preinvoice": None,
                }

            confirmation_result = (
                cls.resolve_confirmed_quantities(
                    cart=cart,
                    accepted_quantities=(
                        accepted_quantities
                    ),
                )
            )

            if confirmation_result[
                "requires_confirmation"
            ]:

                return {
                    "requires_confirmation": True,
                    "shortages": (
                        confirmation_result[
                            "shortages"
                        ]
                    ),
                    "preinvoice": None,
                }

            quantities = (
                confirmation_result[
                    "quantities"
                ]
            )

        # ---------------------------------------------
        # Filter Zero Quantities
        # ---------------------------------------------

        quantities = {
            variant_id: quantity
            for variant_id, quantity
            in quantities.items()
            if quantity > 0
        }

        if not quantities:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "هیچ‌کدام از کالاهای سبد "
                        "موجودی قابل استفاده ندارند."
                    )
                )
            )

        # ---------------------------------------------
        # Shipping
        # ---------------------------------------------

        shipping_method = (
            cls.resolve_shipping_method(
                shipping_method_id=(
                    shipping_method_id
                ),
            )
        )

        # ---------------------------------------------
        # Pricing & Product Discounts
        # ---------------------------------------------

        pricing_result = (
            CheckoutPricingService.calculate(
                cart=cart,
                quantities=quantities,
            )
        )

        calculated_subtotal = (
            pricing_result[
                "subtotal"
            ]
        )

        items_discount_amount = pricing_result.get(
            "total_items_discount",
            Decimal("0"),
        )

        original_total_price = (
            calculated_subtotal + items_discount_amount
        )

        # ---------------------------------------------
        # Personal Discount
        # ---------------------------------------------

        discount_result = (
            CheckoutDiscountService.apply(
                subtotal=calculated_subtotal,
                code=discount_code,
                user=user,
            )
        )

        personal_discount_amount = (
            discount_result[
                "personal_discount_amount"
            ]
        )

        final_total_price = (
            discount_result[
                "total"
            ]
        )

        total_discount_amount = (
            items_discount_amount + personal_discount_amount
        )

        # ---------------------------------------------
        # Total Discount Percentage
        # ---------------------------------------------

        if original_total_price > Decimal("0"):

            total_discount_percent = (
                (original_total_price - final_total_price)
                / original_total_price
            ) * Decimal("100")

            # گرد کردن درصد تا ۲ رقم اعشار
            total_discount_percent = round(
                total_discount_percent,
                2
            )

        else:

            total_discount_percent = Decimal("0")

        # ---------------------------------------------
        # Attach Detailed Financials to Pricing Result
        # ---------------------------------------------

        pricing_result.update(
            {
                "original_total": original_total_price,      # قیمت اولیه کل بدون هیچ تخفیفی
                "final_total": final_total_price,            # قیمت نهایی کل قابل پرداخت
                "items_discount_amount": items_discount_amount,    # مبلغ تخفیف مستقیم محصولات
                "personal_discount_amount": personal_discount_amount,  # مبلغ تخفیف کد تخفیف
                "discount_amount": total_discount_amount,    # مجموع کل تخفیف‌ها
                "discount_percent": total_discount_percent,  # درصد کل تخفیف
            }
        )

        # ---------------------------------------------
        # Snapshots
        # ---------------------------------------------

        customer_snapshot = (
            SnapshotService
            .create_customer_snapshot(
                user=user,
            )
        )

        address_snapshot = (
            SnapshotService
            .create_address_snapshot(
                user=user,
                address_data=address_data,
            )
        )

        shipping_snapshot = (
            SnapshotService
            .create_shipping_snapshot(
                shipping_method=(
                    shipping_method
                ),
            )
        )

        # ---------------------------------------------
        # PreInvoice Creation
        # ---------------------------------------------

        preinvoice = (
            PreInvoiceService.create(
                user=user,
                pricing_result=(
                    pricing_result
                ),
                discount_code=(
                    discount_code
                ),
                customer_snapshot=(
                    customer_snapshot
                ),
                address_snapshot=(
                    address_snapshot
                ),
                shipping_method_snapshot=(
                    shipping_snapshot
                ),
            )
        )

        return {
            "requires_confirmation": False,
            "shortages": [],
            "preinvoice": preinvoice,
        }

    # =====================================================
    # Create Order Entity From PreInvoice Data
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_order(
        cls,
        pre_invoice,
    ):

        # =================================================
        # 1. Create Order
        # =================================================

        order = Order.objects.create(
            user=pre_invoice.user,

            status=OrderStatus.PENDING,

            # -------------------------------------------------
            # Financial Snapshot From PreInvoice
            # -------------------------------------------------

            subtotal=pre_invoice.subtotal,

            original_total=pre_invoice.original_total,

            items_discount_amount=(
                pre_invoice.items_discount_amount
            ),

            personal_discount_amount=(
                pre_invoice.personal_discount_amount
            ),

            discount_amount=(
                pre_invoice.discount_amount
            ),

            discount_percent=(
                pre_invoice.discount_percent
            ),

            discount_code=(
                pre_invoice.discount_code
            ),

            total=pre_invoice.total,

            # -------------------------------------------------
            # Snapshot References
            # -------------------------------------------------

            customer_snapshot=(
                pre_invoice.customer_snapshot
            ),

            address_snapshot=(
                pre_invoice.address_snapshot
            ),

            shipping_method_snapshot=(
                pre_invoice.shipping_method_snapshot
            ),
        )

        # =================================================
        # 2. Create Order Items
        # =================================================

        for pre_invoice_item in (
            pre_invoice.items.select_related(
                "variant",
                "product_snapshot",
            )
        ):

            # -------------------------------------------------
            # Copy PreInvoice Data Exactly
            #
            # No new snapshot is created.
            # No price is recalculated.
            # No inventory is checked.
            # -------------------------------------------------

            OrderItem.objects.create(
                order=order,

                variant=(
                    pre_invoice_item.variant
                ),

                product_snapshot=(
                    pre_invoice_item.product_snapshot
                ),

                quantity=(
                    pre_invoice_item.quantity
                ),

                unit_price=(
                    pre_invoice_item.unit_price
                ),

                discount_amount=(
                    pre_invoice_item.discount_amount
                ),

                total_price=(
                    pre_invoice_item.total_price
                ),
            )

        # =================================================
        # 3. Attach Availability Reservation
        # =================================================

        availability_request = (
            AvailabilityRequest.objects
            .filter(
                pre_invoice=pre_invoice,
            )
            .first()
        )

        if availability_request:

            ReservationService.attach_availability_reservation_to_order(
                order=order,
                availability_request=availability_request,
            )

        return order
