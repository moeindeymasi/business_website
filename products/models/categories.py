from django.core.exceptions import (
    ValidationError,
)

from django.db import (
    models,
)

from django.utils.text import (
    slugify,
)

from common.models import (
    TimeStampedModel,
)

# =========================================================
# Product Category
# =========================================================


class ProductCategory(
    TimeStampedModel,
):

    name = models.CharField(
        verbose_name="نام دسته بندی",
        max_length=100,
    )

    slug = models.SlugField(
        verbose_name="اسلاگ",
        unique=True,
        editable=False,
        allow_unicode=True,
    )

    class Meta:

        verbose_name = (
            "دسته بندی محصول"
        )

        verbose_name_plural = (
            "دسته بندی های محصول"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        self.slug = slugify(
            self.name,
            allow_unicode=True,
        )

        if (
            ProductCategory.objects
            .filter(
                slug=self.slug,
            )
            .exclude(
                pk=self.pk,
            )
            .exists()
        ):

            raise ValidationError(
                {
                    "name": (
                        ".دسته بندی با این نام وجود دارد"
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

        return (
            f"دسته بندی محصول: {self.name}"
        )
