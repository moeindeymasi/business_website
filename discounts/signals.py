from django.db.models.signals import (
    post_save,
    pre_save,
)

from django.dispatch import (
    receiver,
)

from products.models import (
    Product,
    ProductVariant,
)

from .models.automatic import (
    AutomaticDiscount,
)

from .models.referral import (
    ReferralUsage,
)

from .services.automatic_discount import (
    AutomaticDiscountService,
)

from .services.personal_discount import (
    PersonalDiscountService,
)


# =========================================================
# Product Variant
# =========================================================

@receiver(
    post_save,
    sender=ProductVariant,
)
def sync_variant_discount(
    sender,
    instance,
    **kwargs,
):

    AutomaticDiscountService.sync_variant(
        variant=instance,
    )


# =========================================================
# Automatic Discount
# =========================================================

@receiver(
    post_save,
    sender=AutomaticDiscount,
)
def sync_automatic_discount(
    sender,
    instance,
    **kwargs,
):

    products = (
        Product.objects
        .filter(
            automatic_discount=instance,
        )
        .prefetch_related(
            "variants",
        )
    )

    AutomaticDiscountService.sync_products(
        products=products,
    )


# =========================================================
# Product Pre Save (Discount Removal/Change)
# =========================================================

@receiver(
    pre_save,
    sender=Product,
)
def handle_product_discount_change(
    sender,
    instance,
    **kwargs,
):

    if not instance.pk:

        return

    try:

        old_product = (
            Product.objects.get(
                pk=instance.pk,
            )
        )

    except Product.DoesNotExist:

        return

    if (
        old_product.automatic_discount_id
        != instance.automatic_discount_id
    ):

        if (
            old_product.automatic_discount_id
            and not instance.automatic_discount_id
        ):

            AutomaticDiscountService.remove_from_product(
                product=instance,
            )


# =========================================================
# Referral Discount Trigger
# =========================================================

@receiver(
    post_save,
    sender=ReferralUsage,
)
def trigger_referral_discount(
    sender,
    instance,
    created,
    **kwargs,
):

    if created:

        PersonalDiscountService.create_for_referrer(
            user=instance.referrer,
        )
