from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

User = get_user_model()


# =========================================================
# Cart
# =========================================================

class Cart(
    TimeStampedModel,
):

    user = models.OneToOneField(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
        related_name="cart",
        null=True,
        blank=True,
    )

    session_key = models.CharField(
        verbose_name="کلید سشن",
        max_length=255,
        null=True,
        blank=True,
        unique=True,
    )

    class Meta:

        verbose_name = (
            "سبد خرید"
        )

        verbose_name_plural = (
            "سبدهای خرید"
        )

        ordering = (
            "-created_date",
        )

        indexes = [

            models.Index(
                fields=[
                    "session_key",
                ]
            ),

        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(
        self,
    ):

        if self.user:

            return (
                f"Cart - {self.user.username}"
            )

        return (
            f"Guest Cart - {self.session_key}"
        )
