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
    Product,
    ProductImage,
    ProductCategory,
    ProductOption,
    ProductOptionValue,
    ProductVariant,
    ProductReview,
    ProductQuestion,
    ProductQuestionReply,
)


# =========================================================
# Product List Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=Product,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductImage,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductCategory,
)
def clear_product_list_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*product_list*"
        )


# =========================================================
# Product Detail Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=Product,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductImage,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductCategory,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductOption,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductOptionValue,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductVariant,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductReview,
)
def clear_product_detail_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*product_detail*"
        )


# =========================================================
# Product Review List Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductReview,
)
def clear_product_review_list_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*product_review_list*"
        )


# =========================================================
# Product Question List Cache
# =========================================================

@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductQuestion,
)
@receiver(
    [
        post_save,
        post_delete,
    ],
    sender=ProductQuestionReply,
)
def clear_product_question_list_cache(
    sender,
    instance,
    **kwargs,
):

    if hasattr(
        cache,
        "delete_pattern",
    ):

        cache.delete_pattern(
            "*product_question_list*"
        )
