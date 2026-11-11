from discounts.models import (
    AutomaticDiscount,
)
from celery import (
    shared_task,
)

from django.utils import (
    timezone,
)

from products.models import (
    Product,
)

from .services.automatic_discount import (
    AutomaticDiscountService,
)

from common.utils.logger import (
    log_celery,
)


@shared_task
def refresh_automatic_discounts():

    now = timezone.now()

    products = (
        Product.objects
        .select_related(
            "automatic_discount",
        )
        .prefetch_related(
            "variants",
        )
        .filter(
            automatic_discount__isnull=False,
        )
    )

    AutomaticDiscountService.sync_products(
        products=products,
        now=now,
        logger=log_celery,
        log_context={
            "task": "sync_products_discount",
        }
    )

    return (
        f"{products.count()} products synchronized."
    )


@shared_task
def sync_products_discount(
    product_ids,
):

    products = (
        Product.objects
        .filter(
            id__in=product_ids,
        )
        .select_related(
            "automatic_discount",
        )
        .prefetch_related(
            "variants",
        )
    )

    AutomaticDiscountService.sync_products(
        products=products,
        logger=log_celery,
        log_context={
            "task": "sync_products_discount",
        }
    )

    return (
        f"{len(product_ids)} products synchronized."
    )


@shared_task
def refresh_products_price(
    product_ids,
):
    products = (
        Product.objects
        .filter(
            id__in=product_ids,
        )
        .prefetch_related(
            "variants",
        )
    )

    AutomaticDiscountService.remove_from_products(
        products,
        logger=log_celery,
        log_context={
            "task": "sync_products_discount",
        }
    )

    return (
        f"{len(product_ids)} products price refreshed."
    )


@shared_task
def deactivate_expired_automatic_discounts():

    now = timezone.now()

    discounts = (
        AutomaticDiscount.objects
        .filter(
            is_active=True,
            end__lte=now,
        )
    )

    deactivated_count = 0
    products_count = 0

    for discount in discounts:

        discount.deactivate()

        products = (
            Product.objects
            .filter(
                automatic_discount=discount,
            )
            .prefetch_related(
                "variants",
            )
        )

        current_products_count = products.count()

        AutomaticDiscountService.remove_from_products_with_strategy(
            products=products,
            logger=log_celery,
            log_context={
                "task": "deactivate_expired_automatic_discounts",
                "automatic_discount_id": discount.pk,
            },
        )

        deactivated_count += 1
        products_count += current_products_count

        log_celery(
            event="AUTOMATIC_DISCOUNT_DEACTIVATED",
            object_id=discount.pk,
            object_repr=str(discount),
            changes={
                "is_active": {
                    "old": True,
                    "new": False,
                },
            },
        )

    return (
        f"{deactivated_count} discounts deactivated. "
        f"{products_count} products processed."
    )
