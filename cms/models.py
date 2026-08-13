from common.models import (
    TimeStampedModel,
)

from django_ckeditor_5.fields import (
    CKEditor5Field,
)

from django.utils.text import (
    slugify,
)

from django.urls import (
    reverse,
)

from django.db import (
    models,
)

from django.core.exceptions import (
    ValidationError,
)


# =========================================================
# Site Setting
# =========================================================

class SiteSetting(
    TimeStampedModel,
):

    site_name = models.CharField(
        "نام سایت",
        max_length=100,
    )

    logo = models.ImageField(
        "لوگو",
        upload_to="cms/logo/",
    )

    favicon = models.ImageField(
        "فاوآیکون",
        upload_to="cms/favicon/",
        blank=True,
        null=True,
    )

    phone = models.CharField(
        "شماره تماس",
        max_length=20,
    )

    email = models.EmailField(
        "ایمیل",
    )

    address = models.TextField(
        "آدرس",
    )

    seo_title = models.CharField(
        "عنوان SEO",
        max_length=255,
        blank=True,
    )

    seo_description = models.TextField(
        "توضیحات SEO",
        blank=True,
    )

    class Meta:

        verbose_name = (
            "تنظیمات سایت"
        )

        verbose_name_plural = (
            "تنظیمات سایت"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        if (
            not self.pk
            and SiteSetting.objects.exists()
        ):

            raise ValidationError(
                ".فقط یک تنظیمات سایت می‌تواند وجود داشته باشد"
            )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return "تنظیمات سایت"


# =========================================================
# Hero Slider
# =========================================================

class HeroSlider(
    TimeStampedModel,
):

    title = models.CharField(
        "عنوان",
        max_length=200,
    )

    subtitle = models.TextField(
        "زیرعنوان",
    )

    button_text = models.CharField(
        "متن دکمه",
        max_length=50,
        blank=True,
    )

    button_url = models.URLField(
        "لینک دکمه",
        blank=True,
    )

    image = models.ImageField(
        "عکس",
        upload_to="cms/sliders/",
    )

    alt = models.CharField(
        "متن جایگزین عکس",
        max_length=255,
        blank=True,
    )

    order = models.PositiveIntegerField(
        "ترتیب نمایش",
        default=1,
    )

    is_active = models.BooleanField(
        "فعال",
        default=False,
    )

    class Meta:

        verbose_name = "اسلایدر"

        verbose_name_plural = (
            "اسلایدرها"
        )

        ordering = [
            "order",
        ]

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        self.full_clean()

        if not self.alt:
            self.alt = self.title

        super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"اسلایدر : {self.title}"
        )


# =========================================================
# Static Page
# =========================================================

class StaticPage(
    TimeStampedModel,
):

    title = models.CharField(
        "عنوان",
        max_length=200,
    )

    slug = models.SlugField(
        "اسلاگ",
        unique=True,
        editable=False,
        allow_unicode=True,
    )

    content = CKEditor5Field(
        verbose_name="محتوا",
        config_name="default",
    )

    is_active = models.BooleanField(
        "فعال",
        default=False,
    )

    class Meta:

        verbose_name = (
            "صفحه ثابت"
        )

        verbose_name_plural = (
            "صفحات ثابت"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        self.slug = slugify(
            self.title,
            allow_unicode=True,
        )

        if (
            StaticPage.objects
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
                        "صفحه‌ای با این عنوان وجود دارد."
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
    # URL
    # =====================================================

    def get_absolute_url(self):

        return reverse(
            "staticpage-detail",
            kwargs={
                "slug": self.slug,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"صفحه ثابت : {self.title}"
        )


# =========================================================
# FAQ
# =========================================================

class FAQ(
    TimeStampedModel,
):

    question = models.CharField(
        "سؤال",
        max_length=255,
    )

    answer = CKEditor5Field(
        verbose_name="پاسخ",
        config_name="default",
    )

    order = models.PositiveIntegerField(
        "ترتیب نمایش",
        default=1,
    )

    is_active = models.BooleanField(
        "فعال",
        default=False,
    )

    class Meta:

        verbose_name = (
            "سؤال متداول"
        )

        verbose_name_plural = (
            "سؤالات متداول"
        )

        ordering = [
            "order",
        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"سوال متداول : {self.question}"
        )


# =========================================================
# Social Media
# =========================================================

class SocialMedia(
    TimeStampedModel,
):

    platform = models.CharField(
        "نام شبکه اجتماعی",
        max_length=50,
    )

    url = models.URLField(
        "لینک",
    )

    icon = models.CharField(
        "آیکون",
        max_length=50,
        blank=True,
    )

    order = models.PositiveIntegerField(
        "ترتیب نمایش",
        default=1,
    )

    is_active = models.BooleanField(
        "فعال",
        default=False,
    )

    class Meta:

        verbose_name = (
            "شبکه اجتماعی"
        )

        verbose_name_plural = (
            "شبکه‌های اجتماعی"
        )

        ordering = [
            "order",
        ]

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"شبکه اجتماعی : {self.platform}"
        )
