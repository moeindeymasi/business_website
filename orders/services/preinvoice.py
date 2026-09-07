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

            shipping_method_snapshot=(
                shipping_method_snapshot
            ),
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

        log_orders(
            event="PREINVOICE_CREATED",
            object_id=pre_invoice.pk,
            object_repr=str(pre_invoice),
            user=user,
            changes={
                "status": {
                    "old": None,
                    "new": str(
                        pre_invoice.status
                    ),
                },
                "total": {
                    "old": None,
                    "new": str(
                        pre_invoice.total
                    ),
                },
            },
        )

        return pre_invoice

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

        old_status = pre_invoice.status

        PreInvoiceStateMachine.transition(
            pre_invoice_id=pre_invoice.id,
            target_status=PreInvoiceStatus.CONVERTED,
        )

        pre_invoice.refresh_from_db(
            fields=[
                "status",
            ],
        )

        log_orders(
            event="PREINVOICE_CONVERTED",
            object_id=pre_invoice.pk,
            object_repr=str(pre_invoice),
            user=pre_invoice.user,
            changes={
                "status": {
                    "old": str(old_status),
                    "new": str(
                        pre_invoice.status
                    ),
                },
            },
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
