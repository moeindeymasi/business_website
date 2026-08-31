from django.db import models

from common.models import (
    TimeStampedModel,
)


# =========================================================
# Shipping Method
# =========================================================


class ShippingMethod(
    TimeStampedModel,
):

    title = models.CharField(
        verbose_name="عنوان",
        max_length=200,
    )

    code = models.CharField(
        verbose_name="کد",
        max_length=100,
        unique=True,
    )

    is_active = models.BooleanField(
        verbose_name="فعال",
        default=True,
        db_index=True,
    )

    def __str__(
        self,
    ):

        return self.title

    class Meta:

        verbose_name = (
            "روش ارسال"
        )

        verbose_name_plural = (
            "روش‌های ارسال"
        )

        ordering = (
            "-created_date",
        )
