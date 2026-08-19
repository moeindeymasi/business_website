from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)

from django.core.exceptions import (
    ValidationError,
)

User = get_user_model()

# =========================================================
# Referral Usage
# =========================================================


class ReferralUsage(
    models.Model,
):

    referrer = models.ForeignKey(
        User,
        verbose_name="معرف",
        on_delete=models.CASCADE,
        related_name="referrals_made",
    )

    referred_user = models.OneToOneField(
        User,
        verbose_name="کاربر معرفی شده",
        on_delete=models.CASCADE,
        related_name="referred_by",
    )

    used_date = models.DateTimeField(
        verbose_name="تاریخ استفاده",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = (
            "استفاده از کد معرف"
        )

        verbose_name_plural = (
            "استفاده‌های کد معرف"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        if (
            self.referrer_id
            == self.referred_user_id
        ):

            raise ValidationError(
                "کاربر نمی‌تواند خودش را معرفی کند."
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

        return (
            f"{self.referrer.username} → "
            f"{self.referred_user.username}"
        )
