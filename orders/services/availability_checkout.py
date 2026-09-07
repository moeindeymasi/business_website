from decimal import (
    Decimal,
)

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

from ..enums import (
    AvailabilityRequestStatus,
    ReservationStatus,
)

from ..models.snapshot import (
    ShippingMethod,
)

from ..models import (
    Reservation,
)

from .snapshot import (
    SnapshotService,
)

from .pricing import (
    CheckoutPricingService,
)

from .preinvoice import (
    PreInvoiceService,
)

from orders import (
    custom_exceptions,
)

from discounts.services.checkout import (
    CheckoutDiscountService,
)


class AvailabilityRequestCheckoutService:

    # =========================================================
    # Resolve Shipping Method
    # =========================================================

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

    # =========================================================
    # Validate Availability Request
    # =========================================================

    @staticmethod
    def validate_request(
        availability_request,
        user,
    ):

        if (
            availability_request.user_id
            != user.id
        ):

            raise (
                custom_exceptions
                .PermissionDeniedException()
            )

        if (
            availability_request.status
            != AvailabilityRequestStatus.APPROVED
        ):

            raise (
                custom_exceptions
                .InvalidAvailabilityRequestStatusException(
                    detail=(
                        "این درخواست موجودی هنوز "
                        "قابل تبدیل به پیش‌فاکتور نیست."
                    )
                )
            )

        if (
            availability_request.approved_quantity
            <= 0
        ):

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده درخواست "
                        "معتبر نیست."
                    )
                )
            )

        # -----------------------------------------------------
        # Prevent Duplicate Checkout
        # -----------------------------------------------------

        if availability_request.pre_invoice_id:

            raise (
                custom_exceptions
                .InvalidAvailabilityRequestStatusException(
                    detail=(
                        "این درخواست قبلاً به پیش‌فاکتور "
                        "تبدیل شده است."
                    )
                )
            )

    # =========================================================
    # Get Active Availability Reservation
    # =========================================================

    @staticmethod
    def get_active_reservation(
        availability_request,
    ):

        now = timezone.now()

        return (
            Reservation.objects
            .select_for_update()
            .filter(
                availability_request=(
                    availability_request
                ),
                status=(
                    ReservationStatus.ACTIVE
                ),
                expires_date__gt=now,
            )
            .first()
        )

    # =========================================================
    # Check Inventory
    # =========================================================

    @classmethod
    def check_inventory(
        cls,
        variant,
        quantity,
        own_reservation=None,
    ):

        if not variant.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این تنوع محصول فعال نیست."
                    )
                )
            )

        if not variant.product.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این محصول فعال نیست."
                    )
                )
            )

        now = timezone.now()

        active_reserved = (
            Reservation.objects
            .filter(
                variant=variant,
                status=(
                    ReservationStatus.ACTIVE
                ),
                expires_date__gt=now,
            )
        )

        # -----------------------------------------------------
        # Do Not Count Own Availability Reservation
        # -----------------------------------------------------

        if own_reservation:

            active_reserved = (
                active_reserved
                .exclude(
                    pk=own_reservation.pk,
                )
            )

        reserved_quantity = (
            active_reserved
            .aggregate(
                total=Sum(
                    "quantity",
                ),
            )
            ["total"]
            or 0
        )

        available_quantity = max(
            (
                variant.stock
                - reserved_quantity
            ),
            0,
        )

        if quantity > available_quantity:

            return {
                "all_available": False,
                "available_quantity": (
                    available_quantity
                ),
            }

        return {
            "all_available": True,
            "available_quantity": (
                available_quantity
            ),
        }

    # =========================================================
    # Resolve Accepted Quantity
    # =========================================================

    @staticmethod
    def resolve_accepted_quantity(
        availability_request,
        accepted_quantities,
    ):

        variant_id = (
            availability_request.variant_id
        )

        if not accepted_quantities:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده ارسال نشده است."
                    )
                )
            )

        accepted_variant_ids = {
            int(variant_id)
            for variant_id
            in accepted_quantities.keys()
        }

        if accepted_variant_ids != {
            variant_id
        }:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده فقط باید "
                        "برای تنوع همین درخواست ارسال شود."
                    )
                )
            )

        accepted_quantity = (
            accepted_quantities.get(
                str(variant_id)
            )
        )

        if accepted_quantity is None:

            accepted_quantity = (
                accepted_quantities.get(
                    variant_id
                )
            )

        if accepted_quantity is None:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده برای "
                        "این محصول ارسال نشده است."
                    )
                )
            )

        if accepted_quantity <= 0:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده باید "
                        "بیشتر از صفر باشد."
                    )
                )
            )

        if (
            accepted_quantity
            > availability_request.approved_quantity
        ):

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد تایید شده نمی‌تواند "
                        "بیشتر از تعداد تایید شده توسط "
                        "مدیر باشد."
                    )
                )
            )

        return accepted_quantity

    # =========================================================
    # Resolve Checkout Quantity
    # =========================================================

    @classmethod
    def resolve_checkout_quantity(
        cls,
        availability_request,
        variant,
        accepted=False,
        accepted_quantities=None,
    ):

        approved_quantity = (
            availability_request.approved_quantity
        )

        # -----------------------------------------------------
        # Get Existing Availability Reservation
        # -----------------------------------------------------

        reservation = (
            cls.get_active_reservation(
                availability_request=(
                    availability_request
                ),
            )
        )

        # -----------------------------------------------------
        # Existing Reservation
        # -----------------------------------------------------

        if reservation:

            available_quantity = (
                reservation.quantity
            )

            if (
                accepted
                and accepted_quantities
            ):

                accepted_quantity = (
                    cls.resolve_accepted_quantity(
                        availability_request=(
                            availability_request
                        ),
                        accepted_quantities=(
                            accepted_quantities
                        ),
                    )
                )

                if (
                    accepted_quantity
                    <= available_quantity
                ):

                    return {
                        "requires_confirmation": False,
                        "quantity": accepted_quantity,
                        "shortages": [],
                        "reservation": reservation,
                    }

            if (
                available_quantity
                < approved_quantity
            ):

                return {
                    "requires_confirmation": True,
                    "quantity": None,
                    "shortages": [
                        {
                            "variant_id": (
                                variant.id
                            ),
                            "requested_quantity": (
                                approved_quantity
                            ),
                            "available_quantity": (
                                available_quantity
                            ),
                        },
                    ],
                    "reservation": reservation,
                }

            return {
                "requires_confirmation": False,
                "quantity": approved_quantity,
                "shortages": [],
                "reservation": reservation,
            }

        # -----------------------------------------------------
        # No Active Reservation
        # -----------------------------------------------------

        inventory_result = (
            cls.check_inventory(
                variant=variant,
                quantity=approved_quantity,
            )
        )

        # -----------------------------------------------------
        # Everything Available
        # -----------------------------------------------------

        if inventory_result[
            "all_available"
        ]:

            return {
                "requires_confirmation": False,
                "quantity": approved_quantity,
                "shortages": [],
                "reservation": None,
            }

        # -----------------------------------------------------
        # Shortage
        # -----------------------------------------------------

        available_quantity = (
            inventory_result[
                "available_quantity"
            ]
        )

        shortage = {
            "variant_id": (
                variant.id
            ),
            "requested_quantity": (
                approved_quantity
            ),
            "available_quantity": (
                available_quantity
            ),
        }

        # -----------------------------------------------------
        # User Has Not Accepted
        # -----------------------------------------------------

        if (
            not accepted
            or not accepted_quantities
        ):

            return {
                "requires_confirmation": True,
                "quantity": None,
                "shortages": [
                    shortage,
                ],
                "reservation": None,
            }

        # -----------------------------------------------------
        # Resolve Accepted Quantity
        # -----------------------------------------------------

        accepted_quantity = (
            cls.resolve_accepted_quantity(
                availability_request=(
                    availability_request
                ),
                accepted_quantities=(
                    accepted_quantities
                ),
            )
        )

        # -----------------------------------------------------
        # Re-check Accepted Quantity
        # -----------------------------------------------------

        accepted_inventory_result = (
            cls.check_inventory(
                variant=variant,
                quantity=accepted_quantity,
            )
        )

        # -----------------------------------------------------
        # Still Not Available
        # -----------------------------------------------------

        if not accepted_inventory_result[
            "all_available"
        ]:

            return {
                "requires_confirmation": True,
                "quantity": None,
                "shortages": [
                    {
                        "variant_id": (
                            variant.id
                        ),
                        "requested_quantity": (
                            accepted_quantity
                        ),
                        "available_quantity": (
                            accepted_inventory_result[
                                "available_quantity"
                            ]
                        ),
                    },
                ],
                "reservation": None,
            }

        return {
            "requires_confirmation": False,
            "quantity": accepted_quantity,
            "shortages": [],
            "reservation": None,
        }

    # =========================================================
    # Create PreInvoice From Availability Request
    # =========================================================

    @classmethod
    @transaction.atomic
    def create_preinvoice(
        cls,
        availability_request,
        user,
        shipping_method_id,
        address_data,
        discount_code=None,
        accepted=False,
        accepted_quantities=None,
    ):

        # -----------------------------------------------------
        # Lock Request
        # -----------------------------------------------------

        availability_request = (
            availability_request.__class__.objects
            .select_for_update()
            .select_related(
                "variant",
                "variant__product",
            )
            .get(
                pk=availability_request.pk,
            )
        )

        # -----------------------------------------------------
        # Validate Request
        # -----------------------------------------------------

        cls.validate_request(
            availability_request=(
                availability_request
            ),
            user=user,
        )

        # -----------------------------------------------------
        # Variant
        # -----------------------------------------------------

        variant = (
            availability_request.variant
        )

        # -----------------------------------------------------
        # Resolve Checkout Quantity
        # -----------------------------------------------------

        quantity_result = (
            cls.resolve_checkout_quantity(
                availability_request=(
                    availability_request
                ),
                variant=variant,
                accepted=accepted,
                accepted_quantities=(
                    accepted_quantities
                ),
            )
        )

        # -----------------------------------------------------
        # Confirmation Required
        # -----------------------------------------------------

        if quantity_result[
            "requires_confirmation"
        ]:

            log_orders(
                event=(
                    "AVAILABILITY_CHECKOUT_CONFIRMATION_REQUIRED"
                ),
                object_id=(
                    availability_request.pk
                ),
                object_repr=(
                    str(availability_request)
                ),
                changes={
                    "requires_confirmation": {
                        "old": False,
                        "new": True,
                    },
                    "shortage_count": {
                        "old": 0,
                        "new": len(
                            quantity_result[
                                "shortages"
                            ]
                        ),
                    },
                },
            )

            return {
                "requires_confirmation": True,
                "shortages": (
                    quantity_result[
                        "shortages"
                    ]
                ),
                "preinvoice": None,
            }

        quantity = (
            quantity_result[
                "quantity"
            ]
        )

        # -----------------------------------------------------
        # Shipping
        # -----------------------------------------------------

        shipping_method = (
            cls.resolve_shipping_method(
                shipping_method_id=(
                    shipping_method_id
                ),
            )
        )

        # -----------------------------------------------------
        # Pricing
        # -----------------------------------------------------

        pricing_result = (
            CheckoutPricingService
            .calculate_for_variant(
                variant=variant,
                quantity=quantity,
            )
        )

        # -----------------------------------------------------
        # Pricing Values
        # -----------------------------------------------------

        calculated_subtotal = (
            pricing_result[
                "subtotal"
            ]
        )

        items_discount_amount = (
            pricing_result.get(
                "total_items_discount",
                Decimal("0"),
            )
        )

        original_total_price = (
            calculated_subtotal
            + items_discount_amount
        )

        # -----------------------------------------------------
        # Personal Discount
        # -----------------------------------------------------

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
            items_discount_amount
            + personal_discount_amount
        )

        # -----------------------------------------------------
        # Discount Percentage
        # -----------------------------------------------------

        if original_total_price > Decimal("0"):

            total_discount_percent = (
                (
                    original_total_price
                    - final_total_price
                )
                / original_total_price
            ) * Decimal("100")

            total_discount_percent = round(
                total_discount_percent,
                2,
            )

        else:

            total_discount_percent = (
                Decimal("0")
            )

        # -----------------------------------------------------
        # Attach Financials
        # -----------------------------------------------------

        pricing_result.update(
            {
                "original_total": (
                    original_total_price
                ),

                "final_total": (
                    final_total_price
                ),

                "items_discount_amount": (
                    items_discount_amount
                ),

                "personal_discount_amount": (
                    personal_discount_amount
                ),

                "discount_amount": (
                    total_discount_amount
                ),

                "discount_percent": (
                    total_discount_percent
                ),
            }
        )

        # -----------------------------------------------------
        # Customer Snapshot
        # -----------------------------------------------------

        customer_snapshot = (
            SnapshotService
            .create_customer_snapshot(
                user=user,
            )
        )

        # -----------------------------------------------------
        # Address Snapshot
        # -----------------------------------------------------

        address_snapshot = (
            SnapshotService
            .create_address_snapshot(
                user=user,
                address_data=address_data,
            )
        )

        # -----------------------------------------------------
        # Shipping Snapshot
        # -----------------------------------------------------

        shipping_snapshot = (
            SnapshotService
            .create_shipping_snapshot(
                shipping_method=(
                    shipping_method
                ),
            )
        )

        # -----------------------------------------------------
        # Create PreInvoice
        # -----------------------------------------------------

        pre_invoice = (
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

        # -----------------------------------------------------
        # Link PreInvoice To Request
        # -----------------------------------------------------

        availability_request.pre_invoice = (
            pre_invoice
        )

        availability_request.save(
            update_fields=[
                "pre_invoice",
                "updated_date",
            ],
        )

        log_orders(
            event=(
                "AVAILABILITY_REQUEST_PREINVOICE_CREATED"
            ),
            object_id=(
                availability_request.pk
            ),
            object_repr=(
                str(availability_request)
            ),
            changes={
                "pre_invoice_id": {
                    "old": None,
                    "new": pre_invoice.pk,
                },
                "quantity": {
                    "old": (
                        availability_request
                        .approved_quantity
                    ),
                    "new": quantity,
                },
            },
        )

        return {
            "requires_confirmation": False,
            "shortages": [],
            "preinvoice": pre_invoice,
        }
