from django.conf import (
    settings,
)

from django.db import (
    models,
)

from django.db.models import (
    Q,
)


class ViewedProduct(models.Model):

    # =========================================================
    # User
    # =========================================================

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
        related_name="viewed_products",
        null=True,
        blank=True,
        db_index=True,
    )

    # =========================================================
    # Session
    # =========================================================

    session_key = models.CharField(
        verbose_name="کلید سشن",
        max_length=255,
        null=True,
        blank=True,
        db_index=True,
    )

    # =========================================================
    # Product
    # =========================================================

    product = models.ForeignKey(
        "products.Product",
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="viewed_sessions",
    )

    # =========================================================
    # Viewed Date
    # =========================================================

    viewed_date = models.DateTimeField(
        verbose_name="تاریخ مشاهده",
        auto_now=True,
        db_index=True,
    )

    class Meta:

        verbose_name = "محصول مشاهده شده"
        verbose_name_plural = "محصولات مشاهده شده"

        constraints = [

            # -------------------------------------------------
            # Authenticated User
            # -------------------------------------------------

            models.UniqueConstraint(
                fields=[
                    "user",
                    "product",
                ],
                condition=Q(
                    user__isnull=False,
                ),
                name="unique_user_viewed_product",
            ),

            # -------------------------------------------------
            # Guest Session
            # -------------------------------------------------

            models.UniqueConstraint(
                fields=[
                    "session_key",
                    "product",
                ],
                condition=Q(
                    session_key__isnull=False,
                ),
                name="unique_session_viewed_product",
            ),

        ]

        ordering = [
            "-viewed_date",
        ]

    # =========================================================
    # String
    # =========================================================

    def __str__(self):

        if self.user:

            return (
                f"{self.product.title} - "
                f"{self.user}"
            )

        return (
            f"{self.product.title} - "
            f"{self.session_key}"
        )
