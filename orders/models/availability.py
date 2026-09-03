from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)
from django.urls import (
    reverse,
)

from common.models import (
    TimeStampedModel,
)

from ..enums import (
    AvailabilityRequestStatus,
)

from .preinvoice import (
    PreInvoice,
)

from products.models.product_relations import (
    ProductVariant,
)

User = get_user_model()


# =========================================================
# Availability Request
# =========================================================

class AvailabilityRequest(
    TimeStampedModel,
):

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
        related_name="availability_requests",
    )

    variant = models.ForeignKey(
        ProductVariant,
        verbose_name="تنوع محصول",
        on_delete=models.CASCADE,
        related_name="availability_requests",
    )

    quantity = models.PositiveIntegerField(
        verbose_name="تعداد درخواستی",
        default=1,
    )

    approved_quantity = models.PositiveIntegerField(
        verbose_name="تعداد تایید شده",
        default=0,
    )

    status = models.CharField(
        verbose_name="وضعیت درخواست",
        max_length=20,
        choices=AvailabilityRequestStatus.choices,
        default=AvailabilityRequestStatus.PENDING,
    )

    admin_note = models.TextField(
        verbose_name="یادداشت مدیر",
        blank=True,
    )

    pre_invoice = models.OneToOneField(
        PreInvoice,
        verbose_name="پیش‌فاکتور صادر شده",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="availability_request",
    )

    class Meta:

        verbose_name = "درخواست موجودی"

        verbose_name_plural = "درخواست‌های موجودی"

        ordering = [
            "-created_date",
        ]

    # =====================================================
    # URL
    # =====================================================

    def get_absolute_url(self):

        return reverse(
            "availabilityrequest-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"درخواست موجودی {self.id} - کاربر: {self.user}"
        )
