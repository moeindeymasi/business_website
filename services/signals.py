from django.core.cache import (
    cache,
)

from django.db.models.signals import (
    post_delete,
    post_save,
)

from django.dispatch import (
    receiver,
)

from .models import (
    Service,
    ServiceImage,
    ServiceCategory,
)


# =========================================================
# Service Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=Service,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ServiceImage,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ServiceCategory,
)
def clear_service_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*service_list*"
        )

        cache.delete_pattern(
            "*service_detail*"
        )

    else:

        cache.clear()
