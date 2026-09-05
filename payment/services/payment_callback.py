from django.db import (
    transaction,
)


from django.utils import (
    timezone,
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

            raise (
                custom_exceptions
                .PaymentAttemptNotFoundException()
            )

        # -------------------------------------------------
        # 2. Validate Gateway
        # -------------------------------------------------

        if (
            gateway_name
            and payment_attempt.gateway
            != gateway_name
        ):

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

        # if payment_attempt.callback_received:

        #     return payment_attempt

        if payment_attempt.status in [
            PaymentAttemptStatus.PAID,
            PaymentAttemptStatus.FAILED,
        ]:
            return payment_attempt

        # -------------------------------------------------
        # 4. Save Callback
        # -------------------------------------------------

        payment_attempt.callback_received = True
        payment_attempt.callback_data = (
            callback_data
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

            gateway = (
                PaymentGatewayService
                .get_provider(
                    gateway_name=(
                        payment_attempt.gateway
                    ),
                )
            )

            # ---------------------------------------------
            # Verify Payment
            # ---------------------------------------------

            verify_result = (
                gateway.verify(
                    authority=authority,
                    amount=(
                        payment_attempt.amount
                    ),
                )
            )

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

            # ---------------------------------------------
            # Confirm Order
            # ---------------------------------------------

            OrderStateMachine.confirm_after_payment(
                order_id=(
                    payment_attempt.order.id
                ),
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
