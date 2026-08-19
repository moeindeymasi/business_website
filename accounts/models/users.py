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

    # =====================================================
    # Create User
    # =====================================================

    def create_user(
        self,
        username,
        phonenumber,
        password=None,
        email=None,
        **extra_fields,
    ):

        if not username:

            raise ValueError(
                _("The username must be set")
            )

        if not phonenumber:

            raise ValueError(
                _("The phone number must be set")
            )

        username = (
            self.model
            .normalize_username(
                username
            )
        )

        if email:

            email = (
                self.normalize_email(
                    email
                )
            )

        user = self.model(
            username=username,
            phonenumber=phonenumber,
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

    # =====================================================
    # Create Superuser
    # =====================================================

    def create_superuser(
        self,
        username,
        phonenumber,
        password=None,
        email=None,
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
                "Superuser must have is_staff=True"
            )

        if extra_fields.get(
            "is_superuser"
        ) is not True:

            raise ValueError(
                "Superuser must have is_superuser=True"
            )

        return self.create_user(
            username=username,
            phonenumber=phonenumber,
            password=password,
            email=email,
            **extra_fields,
        )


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

    username = models.CharField(
        verbose_name="نام کاربری",
        max_length=150,
        unique=True,
    )

    email = models.EmailField(
        verbose_name="ایمیل",
        max_length=255,
        unique=True,
        blank=True,
        null=True,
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
        verbose_name="کارمند",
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

    USERNAME_FIELD = "username"

    REQUIRED_FIELDS = [
        "phonenumber",
    ]

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    # =====================================================
    # Save
    # =====================================================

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

    # =====================================================
    # Phonenumber Methods
    # =====================================================

    def verify_phonenumber(self):

        if not self.is_phone_verified:

            self.is_phone_verified = True

            self.save(
                update_fields=[
                    "is_phone_verified"
                ]
            )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"کاربر : {self.username}"
        )
