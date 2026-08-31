from django.db import models
from django.db.models import Q

from common.models import (
    TimeStampedModel,
)

from ..enums import (
    ReservationStatus,
)

from .order import (
    Order,
)

from .availability import (
    AvailabilityRequest,
)

from payment.models import (
    PaymentAttempt,
)

from products.models.product_relations import (
    ProductVariant,
)


class Reservation(
    TimeStampedModel,
):

    # =====================================================
    # Order
    # =====================================================

    order = models.ForeignKey(
        Order,
        verbose_name="سفارش",
        on_delete=models.PROTECT,
        related_name="reservations",
        null=True,
        blank=True,
    )

    # =====================================================
    # Availability Request
    # =====================================================

    availability_request = models.ForeignKey(
        AvailabilityRequest,
        verbose_name="درخواست موجودی",
        on_delete=models.PROTECT,
        related_name="reservations",
        null=True,
        blank=True,
    )

    # =====================================================
    # Payment Attempt
    # =====================================================

    payment_attempt = models.ForeignKey(
        PaymentAttempt,
        verbose_name="تلاش پرداخت",
        on_delete=models.PROTECT,
        related_name="reservations",
        null=True,
        blank=True,
    )

    # =====================================================
    # Variant
    # =====================================================

    variant = models.ForeignKey(
        ProductVariant,
        verbose_name="تنوع محصول",
        on_delete=models.PROTECT,
        related_name="reservations",
    )

    # =====================================================
    # Quantity
    # =====================================================

    quantity = models.PositiveIntegerField(
        verbose_name="تعداد رزرو شده",
    )

    # =====================================================
    # Status
    # =====================================================

    status = models.CharField(
        verbose_name="وضعیت رزرو",
        max_length=30,
        choices=ReservationStatus.choices,
        default=ReservationStatus.ACTIVE,
        db_index=True,
    )

    # =====================================================
    # Expiration
    # =====================================================

    expires_date = models.DateTimeField(
        verbose_name="زمان انقضا",
        db_index=True,
    )

    # =====================================================
    # Finalized
    # =====================================================

    finalized_date = models.DateTimeField(
        verbose_name="زمان نهایی شدن",
        null=True,
        blank=True,
    )

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        return (
            f"Reservation #{self.pk}"
        )

    class Meta:

        verbose_name = (
            "رزرو موجودی"
        )

        verbose_name_plural = (
            "رزروهای موجودی"
        )

        ordering = (
            "-created_date",
        )

        constraints = [

            models.CheckConstraint(
                condition=(
                    Q(order__isnull=False)
                    | Q(availability_request__isnull=False)
                ),
                name=(
                    "reservation_has_owner"
                ),
            ),

        ]
