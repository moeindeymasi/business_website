from datetime import (
    timedelta,
)

from django.conf import (
    settings,
)

from django.db import (
    transaction,
)

from django.utils import (
    timezone,
)

from orders import (
    custom_exceptions as orders_custom_exceptions
)

from .. import (
    custom_exceptions,
)

from ..enums import (
    PaymentAttemptStatus,
)

from ..gateways.services import (
    PaymentGatewayService,
)

from ..models import (
    PaymentAttempt,
)

from orders.services.order_creation import (
    OrderCreationService,
)


from orders.services.reservation import (
    ReservationService,
)

from .state_machines import (
    PaymentAttemptStateMachine,
)


class PaymentService:

    # =====================================================
    # Create Payment Attempt
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_payment_attempt(
        cls,
        order_id,
        allow_partial=False,
        accepted_quantities=None,
        confirm_changes=False,
    ):

        # -------------------------------------------------
        # 1. Prepare Accepted Quantities
        # -------------------------------------------------

        if accepted_quantities is None:

            accepted_quantities = {}

        # -------------------------------------------------
        # 2. Final Order Validation
        # -------------------------------------------------

        adjustment_result = (
            OrderCreationService
            .validate_and_adjust_for_payment(
                order_id=order_id,
                allow_partial=allow_partial,
                accepted_quantities=(
                    accepted_quantities
                ),
                confirm_changes=(
                    confirm_changes
                ),
            )
        )

        # -------------------------------------------------
        # 3. Confirmation Required
        # -------------------------------------------------

        if not adjustment_result[
            "is_valid"
        ]:

            return {
                "success": False,
                "requires_confirmation": True,
                "confirmation_type": (
                    adjustment_result.get(
                        "confirmation_type"
                    )
                ),
                "message": (
                    adjustment_result.get(
                        "message"
                    )
                ),
                "shortages": (
                    adjustment_result.get(
                        "shortages",
                        [],
                    )
                ),
                "pricing": (
                    adjustment_result.get(
                        "pricing",
                        {},
                    )
                ),
                "payment_attempt": None,
            }

        # -------------------------------------------------
        # 4. Get Updated Order
        # -------------------------------------------------

        order = adjustment_result[
            "order"
        ]

        pricing = adjustment_result[
            "pricing"
        ]

        # -------------------------------------------------
        # 5. Validate Order Items
        # -------------------------------------------------

        if not order.items.exists():

            raise (
                orders_custom_exceptions
                .OrderValidationException(
                    detail=(
                        "سفارش فاقد آیتم معتبر "
                        "برای پرداخت است."
                    ),
                )
            )

        # -------------------------------------------------
        # 6. Expire Old Pending Attempts
        # -------------------------------------------------

        old_attempts = (
            PaymentAttempt.objects
            .select_for_update()
            .filter(
                order=order,
                status=PaymentAttemptStatus.PENDING,
            )
        )

        for old_attempt in old_attempts:

            PaymentAttemptStateMachine.transition(
                payment_attempt_id=(
                    old_attempt.id
                ),
                target_status=(
                    PaymentAttemptStatus.FAILED
                ),
            )

            ReservationService.release_payment_reservations(
                payment_attempt=old_attempt,
            )

        # -------------------------------------------------
        # 7. Payment Attempt Expiration
        # -------------------------------------------------

        expiration_minutes = (
            getattr(
                settings,
                "PAYMENT_ATTEMPT_EXPIRATION_MINUTES",
                15,
            )
        )

        expires_date = (
            timezone.now()
            + timedelta(
                minutes=expiration_minutes,
            )
        )

        # -------------------------------------------------
        # 8. Create Payment Attempt
        # -------------------------------------------------

        payment_attempt = (
            PaymentAttempt.objects.create(
                order=order,
                gateway=settings.PAYMENT_PROVIDER,
                amount=order.total,
                status=PaymentAttemptStatus.PENDING,
                expires_date=expires_date,
            )
        )

        # -------------------------------------------------
        # 9. Reservation
        #
        # First try to reuse an existing Availability
        # Reservation.
        #
        # If there is no active Availability Reservation,
        # create a normal 15-minute Order Reservation.
        # -------------------------------------------------

        reused_reservation = (
            ReservationService
            .reuse_order_availability_reservation(
                order=order,
                payment_attempt=payment_attempt,
            )
        )

        if not reused_reservation:

            ReservationService.create_order_reservations(
                order=order,
                payment_attempt=payment_attempt,
                items=order.items.all(),
            )

        # -------------------------------------------------
        # 10. Return
        # -------------------------------------------------

        return {
            "success": True,
            "requires_confirmation": False,
            "confirmation_type": None,
            "shortages": [],
            "pricing": pricing,
            "payment_attempt": payment_attempt,
        }

    # =====================================================
    # Initiate Payment
    # =====================================================

    @classmethod
    @transaction.atomic
    def initiate_payment(
        cls,
        payment_attempt_id,
        user,
        callback_url=None,
    ):

        # -------------------------------------------------
        # 1. Lock Payment Attempt
        # -------------------------------------------------

        payment_attempt = (
            PaymentAttempt.objects
            .select_for_update()
            .select_related(
                "order",
            )
            .filter(
                pk=payment_attempt_id,
                order__user=user,
            )
            .first()
        )

        if not payment_attempt:

            raise (
                custom_exceptions
                .PaymentAttemptNotFoundException()
            )

        # -------------------------------------------------
        # 2. Validate State
        # -------------------------------------------------

        if (
            payment_attempt.status
            != PaymentAttemptStatus.PENDING
        ):

            raise (
                custom_exceptions
                .InvalidPaymentAttemptStateException(
                    detail=(
                        "این تلاش پرداخت در وضعیت "
                        "معتبر برای ارسال به درگاه نیست."
                    ),
                )
            )

        # -------------------------------------------------
        # 3. Validate Expiration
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

            raise (
                custom_exceptions
                .PaymentAttemptExpiredException()
            )

        # -------------------------------------------------
        # 4. Resolve Gateway
        # -------------------------------------------------

        gateway_provider = (
            PaymentGatewayService
            .get_provider(
                gateway_name=(
                    payment_attempt.gateway
                ),
            )
        )

        # -------------------------------------------------
        # 5. Callback URL
        # -------------------------------------------------

        if not callback_url:
            callback_url = (
                f"{settings.PAYMENT_CALLBACK_URL}"
                f"/{payment_attempt.gateway}/"
            )

        # -------------------------------------------------
        # 6. Request Payment
        # -------------------------------------------------

        payment_result = (
            gateway_provider
            .request_payment(
                amount=payment_attempt.amount,

                callback_url=callback_url,

                order_id=payment_attempt.order.id,

                description=(
                    f"پرداخت سفارش "
                    f"{payment_attempt.order.order_number}"
                ),

                metadata={
                    "order_id": str(
                        payment_attempt.order.id
                    ),

                    "order_number": (
                        payment_attempt
                        .order
                        .order_number
                    ),
                },
            )
        )

        # -------------------------------------------------
        # 6. Save Authority
        # -------------------------------------------------

        payment_attempt.authority = (
            payment_result[
                "authority"
            ]
        )

        payment_attempt.save(
            update_fields=[
                "authority",
                "updated_date",
            ],
        )

        # -------------------------------------------------
        # 7. Return
        # -------------------------------------------------

        return {
            "payment_attempt": (
                payment_attempt
            ),
            "payment_url": (
                payment_result[
                    "payment_url"
                ]
            ),
        }

    # =====================================================
    # Expire Payment Attempts Batch
    # =====================================================

    @classmethod
    @transaction.atomic
    def expire_expired(
        cls,
    ):

        now = timezone.now()

        expired_payment_attempts = (
            PaymentAttempt.objects
            .select_for_update()
            .filter(
                status=PaymentAttemptStatus.PENDING,
                expires_date__lte=now,
            )
        )

        count = 0

        for payment_attempt in expired_payment_attempts:

            PaymentAttemptStateMachine.transition(
                payment_attempt_id=payment_attempt.id,
                target_status=(
                    PaymentAttemptStatus.EXPIRED
                ),
            )

            count += 1

        return count
