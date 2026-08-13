from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

# =========================================================
# Product Option
# =========================================================


class ProductOption(
    TimeStampedModel,
):

    name = models.CharField(
        verbose_name="نام گزینه",
        max_length=100,
        unique=True,
    )

    class Meta:

        verbose_name = (
            "گزینه محصول"
        )

        verbose_name_plural = (
            "گزینه های محصول"
        )

        ordering = (
            "name",
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return self.name


# =========================================================
# Product Option Value
# =========================================================

class ProductOptionValue(
    TimeStampedModel,
):

    option = models.ForeignKey(
        ProductOption,
        verbose_name="گزینه",
        on_delete=models.CASCADE,
        related_name="values",
    )

    value = models.CharField(
        verbose_name="مقدار",
        max_length=100,
    )

    class Meta:

        verbose_name = (
            "مقدار گزینه"
        )

        verbose_name_plural = (
            "مقادیر گزینه"
        )

        ordering = (
            "option",
            "id",
        )

        constraints = [
            models.UniqueConstraint(
                fields=(
                    "option",
                    "value",
                ),
                name=(
                    "unique_option_value"
                ),
            ),
        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"{self.option.name}: "
            f"{self.value}"
        )
