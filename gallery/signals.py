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
    GalleryCategory,
    GalleryImage,
)


# =========================================================
# Gallery Cache
# =========================================================
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=GalleryCategory,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=GalleryImage,
)
def clear_gallery_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*gallery_image_list*"
        )

    else:

        cache.clear()
