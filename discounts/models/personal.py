from secrets import (
    token_urlsafe,
)

from django.contrib.auth import (
    get_user_model,
)

from django.core.exceptions import (
    ValidationError,
)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

User = get_user_model()


# =========================================================
# Personal Discount Code
# =========================================================

class PersonalDiscountCode(
    TimeStampedModel,
):

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
        related_name="personal_discount_codes",
    )

    code = models.CharField(
        verbose_name="کد تخفیف",
        max_length=32,
        unique=True,
    )

    discount_percent = models.DecimalField(
        verbose_name="درصد تخفیف",
        max_digits=5,
        decimal_places=2,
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

    is_used = models.BooleanField(
        verbose_name="استفاده شده",
        default=False,
    )

    class Meta:

        verbose_name = (
            "کد تخفیف شخصی"
        )

        verbose_name_plural = (
            "کدهای تخفیف شخصی"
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

        if (
            self.user
            and (
                self.user.is_staff
                or self.user.is_superuser
            )
        ):
            raise ValidationError(
                {
                    "user": (
                        "کد تخفیف شخصی برای مدیران و کارکنان مجاز نیست."
                    )
                }
            )

    # =====================================================
    # Generate Code
    # =====================================================

    @staticmethod
    def generate_code():

        while True:

            code = (
                token_urlsafe(8)
                .upper()
                .replace(
                    "-",
                    "",
                )
                .replace(
                    "_",
                    "",
                )
            )

            code = code[:10]

            if not PersonalDiscountCode.objects.filter(
                code=code
            ).exists():

                return code

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        if not self.code:
            self.code = self.generate_code()

        self.full_clean()

        return super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return self.code
