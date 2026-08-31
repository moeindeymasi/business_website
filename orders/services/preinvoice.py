from decimal import (
    Decimal,
)

from django.db import (
    transaction,
)

from ..enums import (
    PreInvoiceStatus,
)

from ..models import (
    PreInvoice,
    PreInvoiceItem,
)

from .state_machines import (
    PreInvoiceStateMachine,
)

from .. import (
    custom_exceptions,
)

from .snapshot import (
    SnapshotService,
)


class PreInvoiceService:

    # =====================================================
    # Create PreInvoice
    # =====================================================

    @classmethod
    @transaction.atomic
    def create(
        cls,
        user,
        pricing_result,
        discount_code,
        customer_snapshot,
        address_snapshot,
        shipping_method_snapshot,
    ):

        pre_invoice = PreInvoice.objects.create(
            user=user,
            status=PreInvoiceStatus.PENDING,
            subtotal=pricing_result.get(
                "subtotal",
                Decimal("0"),
            ),
            discount_amount=pricing_result.get(
                "discount_amount",
                Decimal("0"),
            ),
            discount_code=discount_code,
            total=pricing_result.get(
                "final_total",
                Decimal("0"),
            ),
            original_total=pricing_result.get(
                "original_total",
                Decimal("0"),
            ),
            items_discount_amount=pricing_result.get(
                "items_discount_amount",
                Decimal("0"),
            ),
            personal_discount_amount=pricing_result.get(
                "personal_discount_amount",
                Decimal("0"),
            ),
            discount_percent=pricing_result.get(
                "discount_percent",
                Decimal("0"),
            ),
            customer_snapshot=customer_snapshot,
            address_snapshot=address_snapshot,
            shipping_method_snapshot=shipping_method_snapshot,
        )

        for item_data in pricing_result.get(
            "items",
            [],
        ):

            variant = item_data["variant"]

            product_snapshot = (
                SnapshotService.create_product_snapshot(
                    variant=variant,
                )
            )

            PreInvoiceItem.objects.create(
                preinvoice=pre_invoice,
                product_snapshot=product_snapshot,
                variant=variant,
                quantity=item_data[
                    "quantity"
                ],
                unit_price=item_data[
                    "unit_price"
                ],
                discount_amount=item_data.get(
                    "discount_amount",
                    Decimal("0"),
                ),
                total_price=item_data[
                    "total_price"
                ],
            )

        return pre_invoice

    # # =====================================================
    # # Create PreInvoice From Availability Request
    # # =====================================================

    # @classmethod
    # @transaction.atomic
    # def create_from_availability_request(
    #     cls,
    #     availability_request,
    # ):

    #     quantity = (
    #         availability_request.approved_quantity
    #         or availability_request.quantity
    #     )

    #     unit_price = (
    #         availability_request.variant.price
    #     )

    #     total_price = (
    #         unit_price
    #         * quantity
    #     )

    #     pre_invoice = PreInvoice.objects.create(
    #         user=availability_request.user,
    #         status=PreInvoiceStatus.STOCK_REQUEST_PENDING,
    #         total=total_price,
    #     )

    #     variant = availability_request.variant

    #     product_snapshot = (
    #         SnapshotService.create_product_snapshot(
    #             variant=variant,
    #         )
    #     )

    #     PreInvoiceItem.objects.create(
    #         preinvoice=pre_invoice,
    #         variant=variant,
    #         product_snapshot=product_snapshot,
    #         quantity=quantity,
    #         unit_price=unit_price,
    #         total_price=total_price,
    #     )

    #     return pre_invoice

    # =====================================================
    # Convert PreInvoice
    # =====================================================

    @classmethod
    @transaction.atomic
    def convert_pre_invoice(
        cls,
        pre_invoice_id,
    ):

        pre_invoice = (
            PreInvoice.objects
            .select_for_update()
            .filter(
                pk=pre_invoice_id,
            )
            .first()
        )

        if not pre_invoice:

            raise custom_exceptions.PreInvoiceNotFoundException()

        PreInvoiceStateMachine.transition(
            pre_invoice_id=pre_invoice.id,
            target_status=PreInvoiceStatus.CONVERTED,
        )

        return pre_invoice

    # =====================================================
    # Get PreInvoice
    # =====================================================

    @classmethod
    def get_pre_invoice_by_id(
        cls,
        pre_invoice_id,
        user=None,
    ):

        queryset = (
            PreInvoice.objects
            .select_related(
                "customer_snapshot",
                "address_snapshot",
                "shipping_method_snapshot",
            )
            .prefetch_related(
                "items",
            )
            .filter(
                pk=pre_invoice_id,
            )
        )

        if user is not None:

            queryset = queryset.filter(
                user=user,
            )

        pre_invoice = queryset.first()

        if not pre_invoice:

            raise (
                custom_exceptions
                .PreInvoiceNotFoundException()
            )

        return pre_invoice
