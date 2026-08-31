from django.db import (
    transaction,
)

from django.utils import (
    timezone,
)

from ..enums import (
    AvailabilityRequestStatus,
    OrderStatus,
    ReservationStatus,
    PreInvoiceStatus,
)

from .. import (
    custom_exceptions,
)

from ..models.availability import (
    AvailabilityRequest,
)

from ..models.order import (
    Order,
)

from ..models.reservation import (
    Reservation,
)

from ..models.preinvoice import (
    PreInvoice,
)

# =========================================================
# Order State Machine
# =========================================================


class OrderStateMachine:

    # =====================================================
    # Transitions
    # =====================================================

    TRANSITIONS = {

        OrderStatus.PENDING: {
            OrderStatus.CANCELLED,
        },

        OrderStatus.CONFIRMED: {
            OrderStatus.PROCESSING,
        },

        OrderStatus.PROCESSING: {
            OrderStatus.CONFIRMED,
            OrderStatus.READY_TO_SHIP,
        },

        OrderStatus.READY_TO_SHIP: {
            OrderStatus.PROCESSING,
            OrderStatus.SHIPPED,
        },

        OrderStatus.SHIPPED: {
            OrderStatus.READY_TO_SHIP,
            OrderStatus.DELIVERED,
        },

        OrderStatus.DELIVERED: set(),

        OrderStatus.CANCELLED: set(),
    }

    # =====================================================
    # Exception
    # =====================================================

    @classmethod
    def _raise_invalid_transition(
        cls,
    ):

        raise custom_exceptions.InvalidOrderStatusException()

    # =====================================================
    # Validate Transition
    # =====================================================

    @classmethod
    def can_transition(
        cls,
        current_status,
        target_status,
    ):

        if (
            current_status
            == target_status
        ):

            return False

        return (
            target_status
            in cls.TRANSITIONS.get(
                current_status,
                set(),
            )
        )

    # =====================================================
    # Transition
    # =====================================================

    @classmethod
    @transaction.atomic
    def transition(
        cls,
        order_id,
        target_status,
    ):

        order = (
            Order.objects
            .select_for_update()
            .get(
                pk=order_id,
            )
        )

        if not cls.can_transition(
            order.status,
            target_status,
        ):

            cls._raise_invalid_transition()

        order.status = target_status

        order.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return order

    # =====================================================
    # Confirm After Payment
    # =====================================================

    @classmethod
    @transaction.atomic
    def confirm_after_payment(
        cls,
        order_id,
    ):

        order = (
            Order.objects
            .select_for_update()
            .get(
                pk=order_id,
            )
        )

        if (
            order.status
            != OrderStatus.PENDING
        ):

            cls._raise_invalid_transition()

        order.status = (
            OrderStatus.CONFIRMED
        )

        order.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return order


# =========================================================
# Availability Request State Machine
# =========================================================


class AvailabilityRequestStateMachine:

    # =====================================================
    # Transitions
    # =====================================================

    TRANSITIONS = {

        AvailabilityRequestStatus.PENDING: {
            AvailabilityRequestStatus.APPROVED,
            AvailabilityRequestStatus.REJECTED,
        },

        AvailabilityRequestStatus.APPROVED: {
            AvailabilityRequestStatus.PENDING,
            AvailabilityRequestStatus.REJECTED,
        },

        AvailabilityRequestStatus.REJECTED: {
            AvailabilityRequestStatus.PENDING,
            AvailabilityRequestStatus.APPROVED,
        },

        AvailabilityRequestStatus.COMPLETED: set(),
    }

    # =====================================================
    # Exception
    # =====================================================

    @classmethod
    def _raise_invalid_transition(
        cls,
    ):

        raise custom_exceptions.InvalidAvailabilityRequestStatusException()

    # =====================================================
    # Validate Transition
    # =====================================================

    @classmethod
    def can_transition(
        cls,
        current_status,
        target_status,
    ):

        if (
            current_status
            == target_status
        ):

            return False

        return (
            target_status
            in cls.TRANSITIONS.get(
                current_status,
                set(),
            )
        )

    # =====================================================
    # Transition
    # =====================================================

    @classmethod
    @transaction.atomic
    def transition(
        cls,
        request_id,
        target_status,
    ):

        availability_request = (
            AvailabilityRequest.objects
            .select_for_update()
            .get(
                pk=request_id,
            )
        )

        if not cls.can_transition(
            availability_request.status,
            target_status,
        ):

            cls._raise_invalid_transition()

        availability_request.status = (
            target_status
        )

        availability_request.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return availability_request

    # =====================================================
    # Complete After PreInvoice
    # =====================================================

    @classmethod
    @transaction.atomic
    def complete_after_preinvoice(
        cls,
        request_id,
    ):

        availability_request = (
            AvailabilityRequest.objects
            .select_for_update()
            .get(
                pk=request_id,
            )
        )

        if (
            availability_request.status
            not in {
                AvailabilityRequestStatus.APPROVED,
                AvailabilityRequestStatus.REJECTED,
            }
        ):

            cls._raise_invalid_transition()

        if not availability_request.pre_invoice_id:

            cls._raise_invalid_transition()

        availability_request.status = (
            AvailabilityRequestStatus.COMPLETED
        )

        availability_request.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return availability_request


# =========================================================
# Reservation State Machine
# =========================================================


class ReservationStateMachine:

    # =====================================================
    # Transitions
    # =====================================================

    TRANSITIONS = {

        ReservationStatus.ACTIVE: {
            ReservationStatus.FINALIZED,
            ReservationStatus.RELEASED,
            ReservationStatus.EXPIRED,
        },

        ReservationStatus.FINALIZED: set(),

        ReservationStatus.RELEASED: set(),

        ReservationStatus.EXPIRED: set(),
    }

    # =====================================================
    # Exception
    # =====================================================

    @classmethod
    def _raise_invalid_transition(
        cls,
    ):

        raise custom_exceptions.InvalidReservationStatusException()

    # =====================================================
    # Validate Transition
    # =====================================================

    @classmethod
    def can_transition(
        cls,
        current_status,
        target_status,
    ):

        if (
            current_status
            == target_status
        ):

            return False

        return (
            target_status
            in cls.TRANSITIONS.get(
                current_status,
                set(),
            )
        )

    # =====================================================
    # Transition
    # =====================================================

    @classmethod
    @transaction.atomic
    def transition(
        cls,
        reservation_id,
        target_status,
    ):

        reservation = (
            Reservation.objects
            .select_for_update()
            .get(
                pk=reservation_id,
            )
        )

        if not cls.can_transition(
            reservation.status,
            target_status,
        ):

            cls._raise_invalid_transition()

        reservation.status = (
            target_status
        )

        update_fields = [
            "status",
            "updated_date",
        ]

        if (
            target_status
            == ReservationStatus.FINALIZED
        ):

            reservation.finalized_at = (
                timezone.now()
            )

            update_fields.append(
                "finalized_at",
            )

        reservation.save(
            update_fields=update_fields,
        )

        return reservation

# =========================================================
# PreInvoice State Machine
# =========================================================


class PreInvoiceStateMachine:

    # =====================================================
    # Transitions
    # =====================================================

    TRANSITIONS = {

        PreInvoiceStatus.PENDING: {
            PreInvoiceStatus.CONVERTED,
            PreInvoiceStatus.CONFIRMED,
            PreInvoiceStatus.CANCELLED,
        },

        PreInvoiceStatus.CONVERTED: set(),

        PreInvoiceStatus.CONFIRMED: set(),

        PreInvoiceStatus.CANCELLED: set(),
    }

    # =====================================================
    # Exception
    # =====================================================

    @classmethod
    def _raise_invalid_transition(
        cls,
    ):

        raise custom_exceptions.InvalidPreInvoiceStatusException()

    # =====================================================
    # Validate Transition
    # =====================================================

    @classmethod
    def can_transition(
        cls,
        current_status,
        target_status,
    ):

        if (
            current_status
            == target_status
        ):

            return False

        return (
            target_status
            in cls.TRANSITIONS.get(
                current_status,
                set(),
            )
        )

    # =====================================================
    # Transition
    # =====================================================

    @classmethod
    @transaction.atomic
    def transition(
        cls,
        pre_invoice_id,
        target_status,
    ):

        pre_invoice = (
            PreInvoice.objects
            .select_for_update()
            .get(
                pk=pre_invoice_id,
            )
        )

        if not cls.can_transition(
            pre_invoice.status,
            target_status,
        ):

            cls._raise_invalid_transition()

        pre_invoice.status = (
            target_status
        )

        pre_invoice.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return pre_invoice
