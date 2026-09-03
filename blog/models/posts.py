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

from django.utils import (
    timezone,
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

from ..utils import (
    post_image_upload_path,
)

from ..models.categories import (
    PostCategory,
)

User = get_user_model()


# =========================================================
# Post
# =========================================================

class Post(
    TimeStampedModel,
):

    categories = models.ManyToManyField(
        PostCategory,
        verbose_name="دسته بندی ها",
        blank=True,
        related_name="posts",
    )

    author = models.ForeignKey(
        User,
        verbose_name="نویسنده",
        on_delete=models.SET_NULL,
        null=True,
        related_name="posts",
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

    views = models.PositiveIntegerField(
        verbose_name="تعداد بازدید",
        default=0,
    )

    image = models.ImageField(
        verbose_name="عکس",
        upload_to=post_image_upload_path,
        blank=True,
        null=True,
    )

    short_content = models.CharField(
        verbose_name="متن کوتاه",
        max_length=255,
    )

    content = CKEditor5Field(
        verbose_name="متن",
        config_name="default",
    )

    is_published = models.BooleanField(
        verbose_name="منتشر شده",
        default=False,
    )

    published_date = models.DateTimeField(
        verbose_name="تاریخ انتشار",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "پست"
        verbose_name_plural = "پست ها"

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        self.slug = slugify(
            self.title,
            allow_unicode=True,
        )

        if (
            Post.objects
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
                        ".پستی با این عنوان وجود دارد"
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

        if (
            self.is_published
            and self.published_date is None
        ):

            self.published_date = (
                timezone.now()
            )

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
            "post-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"پست: {self.title}"
        )
