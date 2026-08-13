from django.core.cache import (
    cache,
)

from django.db.models.signals import (
    post_delete,
    post_save,
)

from django.dispatch import (
    receiver
)

from .models import (
    Comment,
    Post,
    PostCategory,
)


# =========================================================
# Post Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete
    ],
    sender=Post,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=PostCategory,
)
def clear_post_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*post_list*"
        )

        cache.delete_pattern(
            "*post_detail*"
        )

    else:

        cache.clear()

# =========================================================
# Comment Cache
# =========================================================


@receiver(
    [post_save, post_delete],
    sender=Comment,
)
def clear_post_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*post_comment_list*"
        )

    else:

        cache.clear()
