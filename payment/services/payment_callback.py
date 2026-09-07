from django.db import (
    transaction,
)

from django.utils import (
    timezone,
)

from common.utils.logger import (
    log_payment,
)

from .. import (
    custom_exceptions,
)

from orders.enums import (
    OrderStatus,
)

from ..enums import (
    PaymentAttemptStatus,
)

from ..gateways.services import (
    PaymentGatewayService,
)

from orders.models import (
    PaymentAttempt,
)

from orders.services.reservation import (
    ReservationService,
)

from orders.services.state_machines import (
    OrderStateMachine,
)

from .state_machines import (
    PaymentAttemptStateMachine,
)

from discounts.services.personal_discount import (
    PersonalDiscountService,
)


class PaymentCallbackService:

    # =====================================================
    # Handle Callback
    # =====================================================

    @classmethod
    @transaction.atomic
    def handle_callback(
        cls,
        authority,
        status_param,
        callback_data=None,
        gateway_name=None,
    ):

        # -------------------------------------------------
        # 1. Find Payment Attempt
        # -------------------------------------------------

        payment_attempt = (
            PaymentAttempt.objects
            .select_for_update()
            .select_related(
                "order",
            )
            .filter(
                authority=authority,
            )
            .first()
        )

        if not payment_attempt:

            log_payment(
                event="PAYMENT_CALLBACK_ATTEMPT_NOT_FOUND",
                status="failed",
                gateway=gateway_name,
            )

            raise (
                custom_exceptions
                .PaymentAttemptNotFoundException()
            )

        log_payment(
            event="PAYMENT_CALLBACK_RECEIVED",
            object_id=payment_attempt.id,
            user=payment_attempt.order.user,
            status=payment_attempt.status,
            order_id=payment_attempt.order.id,
            gateway=payment_attempt.gateway,
            callback_gateway=gateway_name,
            callback_status=str(status_param),
        )

        # -------------------------------------------------
        # 2. Validate Gateway
        # -------------------------------------------------

        if (
            gateway_name
            and payment_attempt.gateway
            != gateway_name
        ):

            log_payment(
                event="PAYMENT_CALLBACK_INVALID_GATEWAY",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="failed",
                order_id=payment_attempt.order.id,
                expected_gateway=payment_attempt.gateway,
                received_gateway=gateway_name,
            )

            raise (
                custom_exceptions
                .InvalidPaymentAttemptStateException(
                    detail=(
                        "درگاه پرداخت callback "
                        "با درگاه این تلاش پرداخت مطابقت ندارد."
                    ),
                )
            )

        # -------------------------------------------------
        # 3. Idempotency
        # -------------------------------------------------

        if payment_attempt.status in [
            PaymentAttemptStatus.PAID,
            PaymentAttemptStatus.FAILED,
        ]:

            log_payment(
                event="PAYMENT_CALLBACK_ALREADY_PROCESSED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status=payment_attempt.status,
                order_id=payment_attempt.order.id,
            )

            return payment_attempt

        # -------------------------------------------------
        # 4. Save Callback
        # -------------------------------------------------

        payment_attempt.callback_received = True
        payment_attempt.callback_data = (
            callback_data
        )

        log_payment(
            event="PAYMENT_CALLBACK_ACCEPTED",
            object_id=payment_attempt.id,
            user=payment_attempt.order.user,
            status=payment_attempt.status,
            order_id=payment_attempt.order.id,
        )

        # -------------------------------------------------
        # 5. Expiration Check
        # -------------------------------------------------

        if (
            payment_attempt.expires_date
            and payment_attempt.expires_date
            <= timezone.now()
        ):

            PaymentAttemptStateMachine.transition(
                payment_attempt_id=(
                    payment_attempt.id
                ),
                target_status=(
                    PaymentAttemptStatus.FAILED
                ),
            )

            ReservationService.release_payment_reservations(
                payment_attempt=payment_attempt,
            )

            OrderStateMachine.transition(
                order_id=(
                    payment_attempt.order.id
                ),
                target_status=(
                    OrderStatus.PAYMENT_FAILED
                ),
            )

            payment_attempt.save(
                update_fields=[
                    "callback_received",
                    "callback_data",
                    "updated_date",
                ],
            )

            log_payment(
                event="PAYMENT_CALLBACK_EXPIRED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status=PaymentAttemptStatus.FAILED,
                order_id=payment_attempt.order.id,
                changes={
                    "status": {
                        "old": (
                            PaymentAttemptStatus.PENDING
                        ),
                        "new": (
                            PaymentAttemptStatus.FAILED
                        ),
                    },
                    "order_status": {
                        "new": (
                            OrderStatus.PAYMENT_FAILED
                        ),
                    },
                },
            )

            return payment_attempt

        # -------------------------------------------------
        # 6. Check Gateway Success Status
        # -------------------------------------------------

        is_verified = False

        tracking_code = None

        if status_param in [
            "OK",
            "100",
            "SUCCESS",
            True,
        ]:

            try:

                gateway = (
                    PaymentGatewayService
                    .get_provider(
                        gateway_name=(
                            payment_attempt.gateway
                        ),
                    )
                )

            except Exception as exc:

                log_payment(
                    event=(
                        "PAYMENT_CALLBACK_GATEWAY_RESOLUTION_FAILED"
                    ),
                    object_id=payment_attempt.id,
                    user=payment_attempt.order.user,
                    status="failed",
                    exception=exc,
                    order_id=payment_attempt.order.id,
                    gateway=payment_attempt.gateway,
                )

                raise

            # ---------------------------------------------
            # Verify Payment
            # ---------------------------------------------

            log_payment(
                event="PAYMENT_VERIFICATION_STARTED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="started",
                order_id=payment_attempt.order.id,
                gateway=payment_attempt.gateway,
                amount=str(payment_attempt.amount),
            )

            try:

                verify_result = (
                    gateway.verify(
                        authority=authority,
                        amount=(
                            payment_attempt.amount
                        ),
                    )
                )

            except Exception as exc:

                log_payment(
                    event="PAYMENT_VERIFICATION_FAILED",
                    object_id=payment_attempt.id,
                    user=payment_attempt.order.user,
                    status="failed",
                    exception=exc,
                    order_id=payment_attempt.order.id,
                    gateway=payment_attempt.gateway,
                )

                raise

            # ---------------------------------------------
            # Verify Result
            # ---------------------------------------------

            if verify_result.get(
                "success"
            ):

                is_verified = True

                tracking_code = (
                    verify_result.get(
                        "reference_id"
                    )
                )

                log_payment(
                    event="PAYMENT_VERIFICATION_SUCCEEDED",
                    object_id=payment_attempt.id,
                    user=payment_attempt.order.user,
                    status="success",
                    order_id=payment_attempt.order.id,
                    gateway=payment_attempt.gateway,
                    verification_code=(
                        verify_result.get(
                            "code"
                        )
                    ),
                    reference_received=bool(
                        tracking_code
                    ),
                )

            else:

                log_payment(
                    event="PAYMENT_VERIFICATION_REJECTED",
                    object_id=payment_attempt.id,
                    user=payment_attempt.order.user,
                    status="failed",
                    order_id=payment_attempt.order.id,
                    gateway=payment_attempt.gateway,
                    verification_code=(
                        verify_result.get(
                            "code"
                        )
                    ),
                )

        else:

            log_payment(
                event="PAYMENT_CALLBACK_PAYMENT_REJECTED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="failed",
                order_id=payment_attempt.order.id,
                callback_status=str(status_param),
            )

        # -------------------------------------------------
        # 7. Save Tracking Code
        # -------------------------------------------------

        if tracking_code:

            payment_attempt.tracking_code = (
                tracking_code
            )

        # -------------------------------------------------
        # 8. Successful Payment
        # -------------------------------------------------

        if is_verified:

            PaymentAttemptStateMachine.transition(
                payment_attempt_id=(
                    payment_attempt.id
                ),
                target_status=(
                    PaymentAttemptStatus.PAID
                ),
            )

            # ---------------------------------------------
            # Finalize Reservation
            # ---------------------------------------------

            ReservationService.finalize_order_reservations(
                order=payment_attempt.order,
            )

            log_payment(
                event=(
                    "PAYMENT_RESERVATIONS_FINALIZED"
                ),
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="success",
                order_id=payment_attempt.order.id,
            )

            # ---------------------------------------------
            # Confirm Order
            # ---------------------------------------------

            OrderStateMachine.confirm_after_payment(
                order_id=(
                    payment_attempt.order.id
                ),
            )

            log_payment(
                event="PAYMENT_ORDER_CONFIRMED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="success",
                order_id=payment_attempt.order.id,
                changes={
                    "payment_attempt_status": {
                        "old": (
                            PaymentAttemptStatus.PENDING
                        ),
                        "new": (
                            PaymentAttemptStatus.PAID
                        ),
                    },
                    "order_status": {
                        "new": (
                            OrderStatus.CONFIRMED
                        ),
                    },
                },
            )

            # ---------------------------------------------
            # Create High Purchase Discount
            # ---------------------------------------------

            transaction.on_commit(
                lambda: PersonalDiscountService
                .create_for_high_purchase(
                    user=payment_attempt.order.user,
                    order_total_amount=(
                        payment_attempt.order.total
                    ),
                )
            )

            log_payment(
                event=(
                    "PAYMENT_HIGH_PURCHASE_DISCOUNT_SCHEDULED"
                ),
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="success",
                order_id=payment_attempt.order.id,
            )

        # -------------------------------------------------
        # 9. Failed Payment
        # -------------------------------------------------

        else:

            PaymentAttemptStateMachine.transition(
                payment_attempt_id=(
                    payment_attempt.id
                ),
                target_status=(
                    PaymentAttemptStatus.FAILED
                ),
            )

            # ---------------------------------------------
            # Release Reservation
            # ---------------------------------------------

            ReservationService.release_payment_reservations(
                payment_attempt=payment_attempt,
            )

            log_payment(
                event="PAYMENT_RESERVATIONS_RELEASED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status="success",
                order_id=payment_attempt.order.id,
            )

            # ---------------------------------------------
            # Mark Order Payment Failed
            # ---------------------------------------------

            OrderStateMachine.transition(
                order_id=(
                    payment_attempt.order.id
                ),
                target_status=(
                    OrderStatus.PAYMENT_FAILED
                ),
            )

            log_payment(
                event="PAYMENT_FAILED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status=PaymentAttemptStatus.FAILED,
                order_id=payment_attempt.order.id,
                changes={
                    "payment_attempt_status": {
                        "old": (
                            PaymentAttemptStatus.PENDING
                        ),
                        "new": (
                            PaymentAttemptStatus.FAILED
                        ),
                    },
                    "order_status": {
                        "new": (
                            OrderStatus.PAYMENT_FAILED
                        ),
                    },
                },
            )

        # -------------------------------------------------
        # 10. Save Callback Data
        # -------------------------------------------------

        payment_attempt.save(
            update_fields=[
                "callback_received",
                "callback_data",
                "tracking_code",
                "updated_date",
            ],
        )

        return payment_attempt
