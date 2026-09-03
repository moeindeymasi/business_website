from django.contrib.auth import (
    get_user_model,
)

from django.core.exceptions import (
    ValidationError,
)

from django.db import (
    models,
)

from django.urls import (
    reverse,
)

from django.utils.text import (
    slugify,
)

from django_ckeditor_5.fields import (
    CKEditor5Field,
)

from common.models import (
    TimeStampedModel,
)

from ..models.categories import (
    ServiceCategory,
)

User = get_user_model()


# =========================================================
# Service
# =========================================================

class Service(
    TimeStampedModel,
):

    categories = models.ManyToManyField(
        ServiceCategory,
        verbose_name="دسته بندی ها",
        related_name="services",
        blank=True,
    )

    title = models.CharField(
        verbose_name="عنوان",
        max_length=200,
    )

    slug = models.SlugField(
        verbose_name="اسلاگ",
        unique=True,
        editable=False,
        allow_unicode=True,
    )

    short_description = models.CharField(
        verbose_name="توضیحات کوتاه",
        max_length=255,
    )

    description = CKEditor5Field(
        verbose_name="توضیحات",
        config_name="default",
    )

    is_active = models.BooleanField(
        verbose_name="فعال",
        default=False,
    )

    class Meta:

        verbose_name = "سرویس"

        verbose_name_plural = (
            "سریوس ها"
        )

    # =====================================================
    # Primary Image
    # =====================================================

    @property
    def primary_image(self):

        return (
            self.images
            .filter(
                is_primary=True,
            )
            .first()
        )

    @property
    def primary_image_url(self):

        image = self.primary_image

        if image:

            return image.image.url

        return None

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        self.slug = slugify(
            self.title,
            allow_unicode=True,
        )

        if (
            Service.objects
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
                    "title": (
                        ".سرویسی با این عنوان وجود دارد"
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
    # URL
    # =====================================================

    def get_absolute_url(self):

        return reverse(
            "service-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"سرویس: {self.title}"
        )
