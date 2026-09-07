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

from common.utils.logger import (
    log_payment,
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

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_CONFIRMATION_REQUIRED"
                ),
                object_id=order_id,
                status="confirmation_required",
                details={
                    "confirmation_type": (
                        adjustment_result.get(
                            "confirmation_type"
                        )
                    ),
                    "shortages_count": len(
                        adjustment_result.get(
                            "shortages",
                            [],
                        )
                    ),
                },
            )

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

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_ORDER_INVALID"
                ),
                object_id=order.id,
                status="failed",
                reason="order_has_no_valid_items",
            )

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

        expired_old_attempts_count = 0

        for old_attempt in old_attempts:

            old_status = old_attempt.status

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

            expired_old_attempts_count += 1

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_OLD_PENDING_FAILED"
                ),
                object_id=old_attempt.id,
                user=order.user,
                status="failed",
                changes={
                    "status": {
                        "old": old_status,
                        "new": (
                            PaymentAttemptStatus.FAILED
                        ),
                    }
                },
                order_id=order.id,
                reason="replaced_by_new_payment_attempt",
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

        log_payment(
            event="PAYMENT_ATTEMPT_CREATED",
            object_id=payment_attempt.id,
            user=order.user,
            status=PaymentAttemptStatus.PENDING,
            order_id=order.id,
            gateway=payment_attempt.gateway,
            amount=str(payment_attempt.amount),
            expiration_minutes=expiration_minutes,
            replaced_pending_attempts=(
                expired_old_attempts_count
            ),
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

        if reused_reservation:

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_AVAILABILITY_RESERVATION_REUSED"
                ),
                object_id=payment_attempt.id,
                user=order.user,
                status="success",
                order_id=order.id,
                reservation_reused=True,
            )

        else:

            ReservationService.create_order_reservations(
                order=order,
                payment_attempt=payment_attempt,
                items=order.items.all(),
            )

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_ORDER_RESERVATIONS_CREATED"
                ),
                object_id=payment_attempt.id,
                user=order.user,
                status="success",
                order_id=order.id,
                reservation_reused=False,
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

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_INITIATION_NOT_FOUND"
                ),
                object_id=payment_attempt_id,
                user=user,
                status="failed",
            )

            raise (
                custom_exceptions
                .PaymentAttemptNotFoundException()
            )

        log_payment(
            event="PAYMENT_ATTEMPT_INITIATION_STARTED",
            object_id=payment_attempt.id,
            user=user,
            status=payment_attempt.status,
            order_id=payment_attempt.order.id,
            gateway=payment_attempt.gateway,
            amount=str(payment_attempt.amount),
        )

        # -------------------------------------------------
        # 2. Validate State
        # -------------------------------------------------

        if (
            payment_attempt.status
            != PaymentAttemptStatus.PENDING
        ):

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_INITIATION_INVALID_STATE"
                ),
                object_id=payment_attempt.id,
                user=user,
                status="failed",
                order_id=payment_attempt.order.id,
                changes={
                    "status": {
                        "current": payment_attempt.status,
                        "required": (
                            PaymentAttemptStatus.PENDING
                        ),
                    }
                },
            )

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

            log_payment(
                event="PAYMENT_ATTEMPT_INITIATION_EXPIRED",
                object_id=payment_attempt.id,
                user=user,
                status="failed",
                order_id=payment_attempt.order.id,
                changes={
                    "status": {
                        "old": (
                            PaymentAttemptStatus.PENDING
                        ),
                        "new": (
                            PaymentAttemptStatus.FAILED
                        ),
                    }
                },
            )

            raise (
                custom_exceptions
                .PaymentAttemptExpiredException()
            )

        # -------------------------------------------------
        # 4. Resolve Gateway
        # -------------------------------------------------

        try:

            gateway_provider = (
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
                    "PAYMENT_ATTEMPT_GATEWAY_RESOLUTION_FAILED"
                ),
                object_id=payment_attempt.id,
                user=user,
                status="failed",
                exception=exc,
                order_id=payment_attempt.order.id,
                gateway=payment_attempt.gateway,
            )

            raise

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

        try:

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

        except Exception as exc:

            log_payment(
                event=(
                    "PAYMENT_ATTEMPT_INITIATION_FAILED"
                ),
                object_id=payment_attempt.id,
                user=user,
                status="failed",
                exception=exc,
                order_id=payment_attempt.order.id,
                gateway=payment_attempt.gateway,
                amount=str(payment_attempt.amount),
            )

            raise

        # -------------------------------------------------
        # 7. Save Authority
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

        log_payment(
            event="PAYMENT_ATTEMPT_INITIATED",
            object_id=payment_attempt.id,
            user=user,
            status=PaymentAttemptStatus.PENDING,
            order_id=payment_attempt.order.id,
            gateway=payment_attempt.gateway,
            authority_received=True,
        )

        # -------------------------------------------------
        # 8. Return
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

            log_payment(
                event="PAYMENT_ATTEMPT_EXPIRED",
                object_id=payment_attempt.id,
                user=payment_attempt.order.user,
                status=(
                    PaymentAttemptStatus.EXPIRED
                ),
                order_id=payment_attempt.order_id,
                gateway=payment_attempt.gateway,
                changes={
                    "status": {
                        "old": (
                            PaymentAttemptStatus.PENDING
                        ),
                        "new": (
                            PaymentAttemptStatus.EXPIRED
                        ),
                    }
                },
            )

            count += 1

        log_payment(
            event="PAYMENT_ATTEMPTS_EXPIRATION_BATCH_COMPLETED",
            status="success",
            expired_count=count,
        )

        return count
