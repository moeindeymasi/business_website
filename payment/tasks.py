from celery import (
    shared_task,
)

from .services.payment import (
    PaymentService,
)


# =========================================================
# Expire Reservations
# =========================================================


@shared_task(
    name="payment.expire_expired_payment_attempts",
)
def expire_expired_payment_attempts():

    expired_count = (
        PaymentService
        .expire_expired()
    )

    return (
        f"Expired {expired_count} payment_attempts."
    )
