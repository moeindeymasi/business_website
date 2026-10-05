from django.contrib.auth import (
    get_user_model,
)

from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

from common.mixins.reactions import (
    ReactionMixin,
)

from common.utils.logger import (
    log_products,
)

from ..utils import (
    product_image_upload_path,
)

from .products import (
    Product,
)

from .options import (
    ProductOptionValue,
)

from .specifications import (
    ProductSpecificationValue,
)

from discounts.services.automatic_discount import (
    AutomaticDiscountService,
)

User = get_user_model()

# =========================================================
# Product Image
# =========================================================


class ProductImage(
    TimeStampedModel,
):

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="images",
    )

    option_value = models.ForeignKey(
        ProductOptionValue,
        verbose_name="مقدار گزینه",
        on_delete=models.SET_NULL,
        related_name="images",
        null=True,
        blank=True,
    )

    image = models.ImageField(
        verbose_name="عکس",
        upload_to=product_image_upload_path,
    )

    alt = models.CharField(
        verbose_name="متن جایگزین عکس",
        max_length=255,
        blank=True,
        help_text=(
            "برای سئو و دسترس‌پذیری، "
            "توضیح کوتاهی درباره تصویر وارد کنید."
        ),
    )

    is_primary = models.BooleanField(
        verbose_name="عکس اصلی",
        default=False,
    )

    class Meta:

        verbose_name = "عکس محصول"

        verbose_name_plural = (
            "عکس های محصول"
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

        if self.is_primary:

            (
                ProductImage.objects
                .filter(
                    product=self.product,
                    is_primary=True,
                )
                .exclude(
                    pk=self.pk,
                )
                .update(
                    is_primary=False,
                )
            )

        if not self.alt:

            self.alt = (
                self.product.title
            )

        super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"عکس محصول: "
            f"{self.product.title}"
        )

# =========================================================
# Product Variant
# =========================================================


class ProductVariant(
    TimeStampedModel,
):

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="variants",
    )

    option_values = models.ManyToManyField(
        ProductOptionValue,
        verbose_name="مقادیر گزینه",
        related_name="variants",
        blank=True,
    )

    specification_values = models.ManyToManyField(
        ProductSpecificationValue,
        verbose_name="مقادیر مشخصات",
        related_name="variants",
        blank=True,
    )

    sku = models.CharField(
        verbose_name="SKU",
        max_length=100,
        unique=True,
    )

    price = models.DecimalField(
        verbose_name="قیمت (تومان)",
        max_digits=15,
        decimal_places=0,
    )

    final_price = models.DecimalField(
        verbose_name="قیمت نهایی (تومان)",
        max_digits=15,
        decimal_places=0,
    )

    max_discount_amount = models.DecimalField(
        verbose_name="حداکثر مبلغ تخفیف (تومان)",
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True,
    )

    stock = models.PositiveIntegerField(
        verbose_name="موجودی",
        default=0,
    )

    is_active = models.BooleanField(
        verbose_name="فعال",
        default=True,
    )

    class Meta:

        verbose_name = (
            "تنوع محصول"
        )

        verbose_name_plural = (
            "تنوع های محصول"
        )

        ordering = (
            "-created_date",
        )

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        self.final_price = AutomaticDiscountService.calculate_variant_final_price(
            self,
        )

        return super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        values = (
            self.option_values
            .select_related(
                "option",
            )
            .all()
        )

        if not values:

            return (
                f"{self.product.title} - "
                f"{self.sku}"
            )

        values_text = " / ".join(
            f"{item.option.name}: "
            f"{item.value}"
            for item in values
        )

        return (
            f"{self.product.title} - "
            f"{values_text}"
        )

# =========================================================
# Review Status
# =========================================================


class ReviewStatus(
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
# Product Review
# =========================================================


class ProductReview(
    ReactionMixin,
    models.Model,
):

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.SET_NULL,
        null=True,
        related_name="product_reviews",
    )

    rating = models.PositiveSmallIntegerField(
        verbose_name="امتیاز",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    content = models.TextField(
        verbose_name="متن",
    )

    status = models.CharField(
        verbose_name="وضعیت",
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING,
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

        verbose_name = "نظر محصول"

        verbose_name_plural = "نظرات محصولات"

        ordering = [
            "-created_date",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "product",
                    "user",
                ],
                name="unique_product_review_per_user",
            ),
        ]

    # =====================================================
    # Status Methods
    # =====================================================

    def approve(self):

        if (
            self.status
            != ReviewStatus.APPROVED
        ):

            self.status = (
                ReviewStatus.APPROVED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    def reject(self):

        if (
            self.status
            != ReviewStatus.REJECTED
        ):

            self.status = (
                ReviewStatus.REJECTED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"{self.user} - "
            f"{self.product.title} - "
            f"{self.rating}/5"
        )

# =========================================================
# Product Question Status
# =========================================================


class ProductQuestionStatus(
    models.TextChoices,
):

    OPEN = (
        "open",
        "در انتظار پاسخ",
    )

    ANSWERED = (
        "answered",
        "پاسخ داده شده",
    )


# =========================================================
# Product Question
# =========================================================

class ProductQuestion(
    ReactionMixin,
    models.Model,
):

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="questions",
    )

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.SET_NULL,
        null=True,
        related_name="product_questions",
    )

    content = models.TextField(
        verbose_name="متن",
    )

    status = models.CharField(
        verbose_name="وضعیت",
        max_length=20,
        choices=ProductQuestionStatus.choices,
        default=ProductQuestionStatus.OPEN,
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

        verbose_name = (
            "سؤال محصول"
        )

        verbose_name_plural = (
            "سؤالات محصولات"
        )

        ordering = (
            "-created_date",
        )

    # =====================================================
    # Status Methods
    # =====================================================

    def answer(self):

        if self.status != (
            ProductQuestionStatus.ANSWERED
        ):

            self.status = (
                ProductQuestionStatus.ANSWERED
            )

            self.save(
                update_fields=[
                    "status",
                    "updated_date",
                ]
            )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"سؤال #{self.id} - "
            f"{self.product.title}"
        )


# =========================================================
# Product Question Reply
# =========================================================

class ProductQuestionReply(
    ReactionMixin,
    models.Model,
):

    question = models.ForeignKey(
        ProductQuestion,
        verbose_name="سؤال",
        on_delete=models.CASCADE,
        related_name="replies",
    )

    sender = models.ForeignKey(
        User,
        verbose_name="فرستنده",
        on_delete=models.SET_NULL,
        null=True,
        related_name="product_question_replies",
    )

    content = models.TextField(
        verbose_name="متن",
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

        verbose_name = (
            "پاسخ سؤال محصول"
        )

        verbose_name_plural = (
            "پاسخ‌های سؤالات محصولات"
        )

        ordering = (
            "-created_date",
        )

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        super().save(
            *args,
            **kwargs,
        )

        self.question.answer()

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"پاسخ #{self.id} "
            f"برای سؤال #{self.question.id}"
        )
