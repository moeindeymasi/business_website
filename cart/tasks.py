from celery import shared_task

from django.contrib.auth import get_user_model


from .services.cart import (
    CartService,
)

from common.utils.logger import (
    log_celery,
)


User = get_user_model()


# =========================================================
# Merge Guest Cart
# =========================================================

@shared_task
def merge_guest_cart_task(
    user_id,
    session_key,
):

    try:

        user = User.objects.get(
            pk=user_id,
        )

    except User.DoesNotExist:

        return (
            f"User {user_id} not found."
        )

    CartService.merge_guest_cart(
        user=user,
        session_key=session_key,
        logger=log_celery,
        log_context={
            "task": "merge_guest_cart",
            "user": user,
        }
    )

    return (
        f"Guest cart merged for user {user_id}."
    )
