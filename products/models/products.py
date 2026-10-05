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

from .categories import (
    ProductCategory,
)

from discounts.models.automatic import (
    AutomaticDiscount,
)

from .options import (
    ProductOption,
)

from .specifications import (
    ProductSpecification,
)

# =========================================================
# Product
# =========================================================


class Product(
    TimeStampedModel,
):

    categories = models.ManyToManyField(
        ProductCategory,
        verbose_name="دسته بندی ها",
        related_name="products",
        blank=True,
    )

    # گزینه هایی که این محصول استفاده می کند برای تغییر قیمت
    options = models.ManyToManyField(
        ProductOption,
        verbose_name="گزینه ها",
        related_name="products",
        blank=True,
    )

    # گزینه هایی که این محصول استفاده می کند برای نشان دادن مشخصات

    specifications = models.ManyToManyField(
        ProductSpecification,
        verbose_name="مشخصات",
        related_name="products",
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

    automatic_discount = models.ForeignKey(
        AutomaticDiscount,
        verbose_name="تخفیف خودکار",
        on_delete=models.SET_NULL,
        related_name="products",
        null=True,
        blank=True,
    )

    class Meta:

        verbose_name = "محصول"

        verbose_name_plural = "محصولات"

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
            Product.objects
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
                        ".محصولی با این عنوان وجود دارد"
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
            "product-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"محصول: {self.title}"
        )
