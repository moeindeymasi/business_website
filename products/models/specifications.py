from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)


class ProductSpecification(
    TimeStampedModel,
):

    name = models.CharField(
        verbose_name="نام مشخصات",
        max_length=100,
    )

    class Meta:

        verbose_name = "مشخصه محصول"

        verbose_name_plural = "مشخصات محصول"

        ordering = (
            "name",
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return self.name


class ProductSpecificationValue(
    TimeStampedModel,
):

    specification = models.ForeignKey(
        ProductSpecification,
        verbose_name="مشخصه",
        on_delete=models.CASCADE,
        related_name="values",
    )

    value = models.CharField(
        verbose_name="مقدار",
        max_length=255,
    )

    class Meta:

        verbose_name = "مقدار مشخصه"

        verbose_name_plural = "مقادیر مشخصه"

        ordering = (
            "specification",
            "id",
        )

        constraints = [
            models.UniqueConstraint(
                fields=(
                    "specification",
                    "value",
                ),
                name="unique_specification_value",
            ),
        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"{self.specification.name}: "
            f"{self.value}"
        )
