from django.contrib.auth import (
    get_user_model,
)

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

User = get_user_model()


# =========================================================
# Post Category
# =========================================================

class PostCategory(
    TimeStampedModel,
):

    name = models.CharField(
        verbose_name="نام",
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
            "دسته بندی پست"
        )

        verbose_name_plural = (
            "دسته بندی های پست"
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
            PostCategory.objects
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
            f"دسته بندی پست : {self.name}"
        )
