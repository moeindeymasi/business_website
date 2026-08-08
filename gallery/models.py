from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from common.models import TimeStampedModel


class GalleryCategory(TimeStampedModel):
    name = models.CharField(verbose_name="نام دسته بندی", max_length=100)
    slug = models.SlugField(verbose_name="اسلاگ",
                            unique=True, editable=False, allow_unicode=True,)

    class Meta:
        verbose_name = "دسته بندی گالری"
        verbose_name_plural = "دسته بندی های گالری"

    def clean(self):
        self.slug = slugify(self.name, allow_unicode=True)
        if GalleryCategory.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            raise ValidationError(
                {'name': '.دسته بندی با این نام وجود دارد'}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"دسته بندی گالری: {self.name}"


class GalleryImage(TimeStampedModel):
    categories = models.ManyToManyField(
        GalleryCategory,
        verbose_name="دسته بندی ها",
        related_name="galleries",
        blank=True,
    )
    image = models.ImageField(
        verbose_name="عکس", upload_to="galleries/images/")
    alt = models.CharField(verbose_name="متن جایگزین عکس", max_length=255, blank=True,
                           help_text="برای سئو و دسترس‌پذیری، توضیح کوتاهی درباره تصویر وارد کنید.")
    is_active = models.BooleanField(verbose_name="فعال", default=False)

    class Meta:
        verbose_name = "عکس گالری"
        verbose_name_plural = "عکس های گالری"

    def save(self, *args, **kwargs):
        self.full_clean()

        if not self.alt:
            self.alt = "عکس گالری"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"'عکس گالری': {self.alt}"
