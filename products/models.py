from django.contrib.auth import get_user_model
from django.db.models import Avg

from django.core.exceptions import (
    ValidationError,
)

from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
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

from .utils import (
    product_image_upload_path,
)


User = get_user_model()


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

    # گزینه هایی که این محصول استفاده می کند
    options = models.ManyToManyField(
        "ProductOption",
        verbose_name="گزینه ها",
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

    class Meta:

        verbose_name = "محصول"

        verbose_name_plural = "محصولات"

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
        default=False,
        verbose_name="عکس اصلی",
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

        # -----------------------------------------------
        # فقط یک عکس اصلی برای هر محصول
        # -----------------------------------------------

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

        # -----------------------------------------------
        # Default Alt
        # -----------------------------------------------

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

    sku = models.CharField(
        verbose_name="SKU",
        max_length=100,
        unique=True,
    )

    price = models.DecimalField(
        verbose_name="قیمت",
        max_digits=15,
        decimal_places=0,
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
            "id",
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
# Product Review
# =========================================================


class ProductReview(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="محصول",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="product_reviews",
        verbose_name="کاربر",
    )

    rating = models.PositiveSmallIntegerField(
        verbose_name="امتیاز",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    comment = models.TextField(
        verbose_name="متن نظر",
    )

    is_approved = models.BooleanField(
        default=False,
        verbose_name="تایید شده",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ ایجاد",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="تاریخ بروزرسانی",
    )

    class Meta:

        verbose_name = "نظر محصول"

        verbose_name_plural = "نظرات محصولات"

        ordering = [
            "-created_at",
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
    models.Model,
):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="questions",
        verbose_name="محصول",
    )

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="product_questions",
        verbose_name="کاربر",
    )

    content = models.TextField(
        verbose_name="متن سؤال",
    )

    status = models.CharField(
        max_length=20,
        choices=ProductQuestionStatus.choices,
        default=ProductQuestionStatus.OPEN,
        verbose_name="وضعیت",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ ایجاد",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="آخرین بروزرسانی",
    )

    class Meta:

        verbose_name = (
            "سؤال محصول"
        )

        verbose_name_plural = (
            "سؤالات محصولات"
        )

        ordering = (
            "-created_at",
        )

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
                    "updated_at",
                ]
            )

    def __str__(self):

        return (
            f"سؤال #{self.id} - "
            f"{self.product.title}"
        )


# =========================================================
# Product Question Reply
# =========================================================

class ProductQuestionReply(
    models.Model,
):

    question = models.ForeignKey(
        ProductQuestion,
        on_delete=models.CASCADE,
        related_name="replies",
        verbose_name="سؤال",
    )

    sender = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="product_question_replies",
        verbose_name="پاسخ‌دهنده",
    )

    content = models.TextField(
        verbose_name="متن پاسخ",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ ایجاد",
    )

    class Meta:

        verbose_name = (
            "پاسخ سؤال محصول"
        )

        verbose_name_plural = (
            "پاسخ‌های سؤالات محصولات"
        )

        ordering = (
            "created_at",
        )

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

    def __str__(self):

        return (
            f"پاسخ #{self.id} "
            f"برای سؤال #{self.question.id}"
        )
