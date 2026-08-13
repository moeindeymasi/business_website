import secrets
import string

from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)

from django.core.exceptions import (
    ValidationError,
)

from django.core.validators import (
    RegexValidator,
)

from django.db import (
    models,
)

from django.utils.translation import (
    gettext_lazy as _,
)

from allauth.account.models import (
    EmailAddress,
)

from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)


# =========================================================
# User Manager
# =========================================================

class UserManager(
    BaseUserManager,
):

    def create_user(
        self,
        email,
        password,
        **extra_fields,
    ):

        if not email:

            raise ValueError(
                _("The email must be set")
            )

        email = self.normalize_email(
            email
        )

        user = self.model(
            email=email,
            **extra_fields,
        )

        user.set_password(
            password
        )

        user.save(
            using=self._db
        )

        return user

    def create_superuser(
        self,
        email,
        password,
        **extra_fields,
    ):

        extra_fields.setdefault(
            "is_staff",
            True,
        )

        extra_fields.setdefault(
            "is_superuser",
            True,
        )

        extra_fields.setdefault(
            "is_active",
            True,
        )

        if extra_fields.get(
            "is_staff"
        ) is not True:

            raise ValueError(
                _(
                    "Superuser must have "
                    "is_staff=True"
                )
            )

        if extra_fields.get(
            "is_superuser"
        ) is not True:

            raise ValueError(
                _(
                    "Superuser must have "
                    "is_superuser=True"
                )
            )

        user = self.create_user(
            email,
            password,
            **extra_fields,
        )

        EmailAddress.objects.update_or_create(
            user=user,
            email=user.email,
            defaults={
                "primary": True,
                "verified": True,
            },
        )

        return user


# =========================================================
# Phone Validator
# =========================================================

phone_regex = RegexValidator(
    regex=r"^09\d{9}$",
    message=(
        ".شماره موبایل باید با 09 شروع شود "
        "و 11 رقم باشد"
    ),
)


# =========================================================
# Referral Code Generator
# =========================================================

def generate_referral_code(
    length=10,
):
    """
    تولید کد معرف تصادفی و یکتا.
    """

    alphabet = (
        string.ascii_uppercase
        + string.digits
    )

    while True:

        code = "".join(
            secrets.choice(alphabet)
            for _ in range(length)
        )

        if not User.objects.filter(
            referral_code=code
        ).exists():

            return code


# =========================================================
# User
# =========================================================

class User(
    AbstractBaseUser,
    PermissionsMixin,
):

    email = models.EmailField(
        verbose_name="ایمیل",
        max_length=255,
        unique=True,
    )

    phonenumber = models.CharField(
        verbose_name="شماره تلفن",
        max_length=11,
        unique=True,
        validators=[
            phone_regex,
        ],
    )

    is_phone_verified = models.BooleanField(
        verbose_name="تایید شماره تلفن",
        default=False,
    )

    referral_code = models.CharField(
        verbose_name="کد معرف",
        max_length=10,
        unique=True,
        editable=False,
    )

    points = models.PositiveIntegerField(
        verbose_name="امتیازات",
        default=0,
    )

    is_superuser = models.BooleanField(
        verbose_name="مدیر کل",
        default=False,
    )

    is_staff = models.BooleanField(
        verbose_name="پشتیبان",
        default=False,
    )

    is_active = models.BooleanField(
        verbose_name="فعال",
        default=True,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    updated_date = models.DateTimeField(
        verbose_name="تاریخ بروزرسانی",
        auto_now=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def save(
        self,
        *args,
        **kwargs,
    ):

        if not self.referral_code:

            self.referral_code = (
                generate_referral_code()
            )

        super().save(
            *args,
            **kwargs,
        )

    def activate(self):

        if not self.is_active:

            self.is_active = True

            self.save(
                update_fields=[
                    "is_active"
                ]
            )

    def blacklist_user_refresh_tokens(self):

        tokens = (
            OutstandingToken.objects
            .filter(
                user=self,
                blacklistedtoken__isnull=True,
            )
        )

        for token in tokens:

            BlacklistedToken.objects.get_or_create(
                token=token,
            )

    def deactivate(self):

        if self.is_active:

            self.is_active = False

            self.save(
                update_fields=[
                    "is_active"
                ]
            )

            self.blacklist_user_refresh_tokens()

    def verify_phonenumber(self):

        if not self.is_phone_verified:

            self.is_phone_verified = True

            self.save(
                update_fields=[
                    "is_phone_verified"
                ]
            )

    def __str__(self):

        return (
            f"کاربر : {self.email}"
        )


# =========================================================
# Referral Usage
# =========================================================

class ReferralUsage(models.Model):

    referrer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="referrals_made",
        verbose_name="معرف",
    )

    referred_user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="referred_by",
        verbose_name="کاربر معرفی شده",
    )

    used_date = models.DateTimeField(
        verbose_name="تاریخ استفاده",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = (
            "استفاده از کد معرف"
        )

        verbose_name_plural = (
            "استفاده‌های کد معرف"
        )

    def clean(self):

        if (
            self.referrer_id
            == self.referred_user_id
        ):

            raise ValidationError(
                "کاربر نمی‌تواند خودش را معرفی کند."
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
            f"{self.referrer.email} → "
            f"{self.referred_user.email}"
        )
