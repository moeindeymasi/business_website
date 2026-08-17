from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

from django.core.exceptions import (
    ValidationError,
)

User = get_user_model()

# =========================================================
# Referral Discount Settings
# =========================================================


class ReferralDiscountSettings(
    TimeStampedModel,
):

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

    validity_days = models.PositiveIntegerField(
        verbose_name="مدت اعتبار (روز)",
        default=30,
    )

    class Meta:

        verbose_name = (
            "تنظیمات تخفیف معرفی"
        )

        verbose_name_plural = (
            "تنظیمات تخفیف معرفی"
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

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        self.full_clean()

        if (
            not self.pk
            and ReferralDiscountSettings.objects.exists()
        ):

            raise ValidationError(
                "تنظیمات تخفیف معرفی فقط می‌تواند یک رکورد داشته باشد."
            )

        return super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            "تنظیمات تخفیف معرفی"
        )


# =========================================================
# Purchase Amount Discount Settings
# =========================================================

class PurchaseAmountDiscountSettings(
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

    min_purchase_amount = models.DecimalField(
        verbose_name="حداقل مبلغ خرید (تومان)",
        max_digits=12,
        decimal_places=0,
        default=0,
    )

    validity_days = models.PositiveIntegerField(
        verbose_name="مدت اعتبار (روز)",
        default=7,
    )

    class Meta:

        verbose_name = (
            "تنظیمات تخفیف شخصی"
        )

        verbose_name_plural = (
            "تنظیمات تخفیف‌های شخصی"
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

        if self.min_purchase_amount < 0:

            raise ValidationError(
                {
                    "min_purchase_amount": (
                        "حداقل مبلغ خرید نمی‌تواند منفی باشد."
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
    # String
    # =====================================================

    def __str__(self):

        return self.title
