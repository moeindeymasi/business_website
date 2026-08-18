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
