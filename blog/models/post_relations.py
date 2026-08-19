from django.contrib.auth import (
    get_user_model,
)

from django.core.exceptions import (
    ValidationError,
)

from django.db import (
    models,
)

from django_ckeditor_5.fields import (
    CKEditor5Field,
)

from common.mixins.reactions import (
    ReactionMixin,
)

from ..models.posts import (
    Post,
)

User = get_user_model()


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
        verbose_name="وضعیت",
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
    # Status Methods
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
            f"کامنت نوشته شده با: "
            f"{self.author.username}"
        )
