from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from common.models import TimeStampedModel
from django_ckeditor_5.fields import CKEditor5Field


class ServiceCategory(TimeStampedModel):
    name = models.CharField(verbose_name="نام دسته بندی", max_length=100)
    slug = models.SlugField(verbose_name="اسلاگ",
                            unique=True, editable=False, allow_unicode=True,)

    class Meta:
        verbose_name = "دسته بندی سرویس"
        verbose_name_plural = "دسته بندی های سرویس"

    def clean(self):
        self.slug = slugify(self.name, allow_unicode=True)
        if ServiceCategory.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            raise ValidationError(
                {'name': '.سرویسی با این نام وجود دارد'}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"دسته بندی سرویس: {self.name}"


class Service(TimeStampedModel):
    categories = models.ManyToManyField(
        ServiceCategory,
        verbose_name="دسته بندی ها",
        related_name="services",
        blank=True,
    )
    title = models.CharField(verbose_name="عنوان", max_length=200)
    slug = models.SlugField(verbose_name="اسلاگ",
                            unique=True, editable=False, allow_unicode=True,)
    short_description = models.CharField(
        verbose_name="توضیحات کوتاه", max_length=255)
    # description = models.TextField(verbose_name="توضیحات",)
    description = CKEditor5Field(
        verbose_name="توضیحات",
        config_name="default",
    )
    is_active = models.BooleanField(verbose_name="فعال", default=False)

    class Meta:
        verbose_name = "سرویس"
        verbose_name_plural = "سریوس ها"

    def clean(self):
        self.slug = slugify(self.title, allow_unicode=True)
        if Service.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            raise ValidationError(
                {'title': '.سرویسی با این عنوان وجود دارد'}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def primary_image(self):
        return self.images.filter(
            is_primary=True
        ).first()

    @property
    def primary_image_url(self):
        image = self.primary_image
        if image:
            return image.image.url
        return None

    def get_absolute_url(self):
        return reverse(
            'service-detail',
            kwargs={'slug': self.slug}
        )

    def __str__(self):
        return f"سرویس: {self.title}"


class ServiceImage(TimeStampedModel):
    service = models.ForeignKey(
        Service,
        verbose_name="سرویس",
        on_delete=models.CASCADE,
        related_name="images"
    )
    image = models.ImageField(verbose_name="عکس", upload_to="services/images/")
    alt = models.CharField(verbose_name="متن جایگزین عکس", max_length=255, blank=True,
                           help_text="برای سئو و دسترس‌پذیری، توضیح کوتاهی درباره تصویر وارد کنید.")

    is_primary = models.BooleanField(
        default=False,
        verbose_name="عکس اصلی"
    )

    class Meta:
        verbose_name = "عکس سرویس"
        verbose_name_plural = "عکس های سرویس"

    # def clean(self):
    #     if self.is_primary:
    #         if ServiceImage.objects.filter(
    #             service=self.service,
    #             is_primary=True
    #         ).exclude(pk=self.pk).exists():
    #             raise ValidationError(
    #                 {"is_primary": ".این سرویس عکس اصلی دارد"}
    #             )

    def save(self, *args, **kwargs):
        self.full_clean()
        # ذخیره آخرین عکسی که تیک is_primary آن خورده است
        if self.is_primary:
            ServiceImage.objects.filter(
                service=self.service,
                is_primary=True
            ).exclude(pk=self.pk).update(
                is_primary=False
            )

        if not self.alt:
            self.alt = self.service.title
        super().save(*args, **kwargs)

    def __str__(self):
        return f"عکس سرویس: {self.service.title}"
