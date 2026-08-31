from celery import (
    shared_task,
)

from orders.services.reservation import (
    ReservationService,
)


# =========================================================
# Expire Reservations
# =========================================================


@shared_task(
    name="orders.expire_expired_reservations",
)
def expire_expired_reservations():

    expired_count = (
        ReservationService
        .expire_expired()
    )

    return (
        f"Expired {expired_count} reservations."
    )
