from django.core.exceptions import (
    ValidationError,
)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)


# =========================================================
# Automatic Discount
# =========================================================

class AutomaticDiscount(
    TimeStampedModel,
):

    title = models.CharField(
        verbose_name="عنوان",
        max_length=200,
    )

    discount_percent = models.DecimalField(
        verbose_name="درصد تخفیف",
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    max_discount_amount = models.DecimalField(
        verbose_name="حداکثر مبلغ تخفیف (تومان)",
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True,
    )

    start = models.DateTimeField(
        verbose_name="تاریخ شروع",
    )

    end = models.DateTimeField(
        verbose_name="تاریخ پایان",
    )

    is_active = models.BooleanField(
        verbose_name="فعال",
        default=True,
    )

    class Meta:

        verbose_name = (
            "تخفیف خودکار"
        )

        verbose_name_plural = (
            "تخفیف‌های خودکار"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        if (
            self.discount_percent < 0
            or self.discount_percent > 100
        ):

            raise ValidationError(
                {
                    "discount_percent": (
                        "درصد تخفیف باید بین ۰ تا ۱۰۰ باشد."
                    )
                }
            )

        if (
            self.max_discount_amount is not None
            and self.max_discount_amount < 0
        ):

            raise ValidationError(
                {
                    "max_discount_amount": (
                        "حداکثر مبلغ تخفیف نمی‌تواند منفی باشد."
                    )
                }
            )

        if self.end <= self.start:

            raise ValidationError(
                {
                    "end": (
                        "تاریخ پایان باید بعد از تاریخ شروع باشد."
                    )
                }
            )

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        self.full_clean()

        return super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # Is_active Methods
    # =====================================================

    def activate(self):

        if not self.is_active:

            self.is_active = True

            self.save(
                update_fields=[
                    "is_active"
                ]
            )

    def deactivate(self):

        if self.is_active:

            self.is_active = False

            self.save(
                update_fields=[
                    "is_active"
                ]
            )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return self.title
