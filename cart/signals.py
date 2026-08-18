from django.db.models.signals import (
    post_save,
)

from django.dispatch import (
    receiver,
)

from django.contrib.auth import (
    get_user_model,
)


from .models import (
    Cart,
)

from common.utils.logger import (
    log_admin,
)

User = get_user_model()


# =========================================================
# Create User Cart
# =========================================================

@receiver(
    post_save,
    sender=User,
)
def create_user_cart(
    sender,
    instance,
    created,
    **kwargs,
):

    if (
        created
        and not (
            instance.is_superuser
            or instance.is_staff
        )
    ):

        Cart.objects.create(
            user=instance,
        )
