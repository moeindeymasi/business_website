from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)

from ..utils import (
    profile_image_upload_path,
)


User = get_user_model()


# =========================================================
# Profile
# =========================================================

class Profile(models.Model):

    user = models.OneToOneField(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
    )

    first_name = models.CharField(
        verbose_name="نام",
        max_length=50,
        blank=True,
        null=True,
    )

    last_name = models.CharField(
        verbose_name="نام خانوادگی",
        max_length=50,
        blank=True,
        null=True,
    )

    image = models.ImageField(
        verbose_name="عکس",
        upload_to=profile_image_upload_path,
        null=True,
        blank=True,
    )

    description = models.TextField(
        verbose_name="توضیحات",
        blank=True,
        null=True,
    )

    province = models.CharField(
        verbose_name="استان",
        max_length=100,
        blank=True,
        null=True,
    )

    city = models.CharField(
        verbose_name="شهر",
        max_length=100,
        blank=True,
        null=True,
    )

    address = models.TextField(
        verbose_name="آدرس",
        blank=True,
        null=True,
    )

    postal_code = models.CharField(
        verbose_name="کد پستی",
        max_length=10,
        blank=True,
        null=True,
    )

    birth_date = models.DateField(
        verbose_name="تاریخ تولد",
        blank=True,
        null=True,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    updated_date = models.DateTimeField(
        verbose_name="تاریخ بروزرسانی",
        auto_now=True,
    )

    class Meta:
        verbose_name = "پروفایل"
        verbose_name_plural = "پروفایل ها"

    # =====================================================
    # Full Name
    # =====================================================

    def get_full_name(self):

        full_name = " ".join(
            part
            for part in (
                self.first_name,
                self.last_name,
            )
            if part
        )

        return full_name or None

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"پروفایل : {self.user.username}"
        )
