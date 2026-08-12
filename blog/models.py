from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from django_ckeditor_5.fields import (
    CKEditor5Field,
)

from common.models import (
    TimeStampedModel,
)

from common.mixins.reactions import (
    ReactionMixin,
)

from .utils import (
    post_image_upload_path,
)

User = get_user_model()


# =========================================================
# Post Category
# =========================================================

class PostCategory(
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
            "دسته بندی پست"
        )

        verbose_name_plural = (
            "دسته بندی های پست"
        )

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

    def __str__(self):

        return (
            f"دسته بندی پست : {self.name}"
        )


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

    def get_absolute_url(self):

        return reverse(
            "post-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    def __str__(self):

        return (
            f"پست: {self.title}"
        )


# =========================================================
# Comment Status
# =========================================================

class CommentStatus(
    models.TextChoices,
):

    PENDING = (
        "pending",
        "در انتظار",
    )

    APPROVED = (
        "approved",
        "تایید شده",
    )

    REJECTED = (
        "rejected",
        "رد شده",
    )


# =========================================================
# Comment
# =========================================================

class Comment(
    ReactionMixin,
    models.Model,
):

    author = models.ForeignKey(
        User,
        verbose_name="نویسنده",
        on_delete=models.SET_NULL,
        null=True,
        related_name="comments",
    )

    post = models.ForeignKey(
        Post,
        verbose_name="پست",
        on_delete=models.CASCADE,
        related_name="comments",
    )

    content = CKEditor5Field(
        verbose_name="متن",
        config_name="default",
    )

    status = models.CharField(
        max_length=20,
        choices=CommentStatus.choices,
        default=CommentStatus.PENDING,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    like_count = models.PositiveIntegerField(
        verbose_name="تعداد لایک",
        default=0,
    )

    dislike_count = models.PositiveIntegerField(
        verbose_name="تعداد دیسلایک",
        default=0,
    )

    class Meta:
        verbose_name = "کامنت"
        verbose_name_plural = "کامنت ها"

    # =====================================================
    # Status
    # =====================================================

    def approve(self):

        if (
            self.status
            != CommentStatus.APPROVED
        ):

            self.status = (
                CommentStatus.APPROVED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    def reject(self):

        if (
            self.status
            != CommentStatus.REJECTED
        ):

            self.status = (
                CommentStatus.REJECTED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        if (
            self.post
            and not self.post.is_published
        ):

            raise ValidationError(
                {
                    "post": (
                        "امکان ثبت کامنت برای "
                        "پست منتشر نشده وجود ندارد."
                    )
                }
            )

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

    def __str__(self):

        return (
            f"کامنت نوشته شده با: "
            f"{self.author.email}"
        )
