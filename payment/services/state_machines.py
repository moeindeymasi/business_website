from django.db import (
    transaction,
)

from ..models import (
    PaymentAttempt,
)

from ..enums import (
    PaymentAttemptStatus,
)

from .. import (
    custom_exceptions,
)

# =========================================================
# Payment State Machine
# =========================================================


class PaymentAttemptStateMachine:

    # =====================================================
    # Transitions
    # =====================================================

    TRANSITIONS = {

        PaymentAttemptStatus.PENDING: {
            PaymentAttemptStatus.PAID,
            PaymentAttemptStatus.FAILED,
            PaymentAttemptStatus.EXPIRED,
            PaymentAttemptStatus.CANCELLED,
        },

        PaymentAttemptStatus.PAID: set(),

        PaymentAttemptStatus.FAILED: set(),

        PaymentAttemptStatus.EXPIRED: set(),

        PaymentAttemptStatus.CANCELLED: set(),
    }

    # =====================================================
    # Exception
    # =====================================================

    @classmethod
    def _raise_invalid_transition(
        cls,
    ):

        raise custom_exceptions.InvalidPaymentAttemptStatusException()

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
        payment_attempt_id,
        target_status,
    ):

        payment_attempt = (
            PaymentAttempt.objects
            .select_for_update()
            .get(
                pk=payment_attempt_id,
            )
        )

        if not cls.can_transition(
            payment_attempt.status,
            target_status,
        ):

            cls._raise_invalid_transition()

        payment_attempt.status = (
            target_status
        )

        payment_attempt.save(
            update_fields=[
                "status",
                "updated_date",
            ],
        )

        return payment_attempt
