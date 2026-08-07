from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils.translation import gettext_lazy as _
from allauth.account.models import EmailAddress
from django.core.validators import RegexValidator
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken


class UserManager(BaseUserManager):
    def create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError(_("The email must be set"))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        # user.save()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        user = self.create_user(email, password, **extra_fields)

        # for allauth email verification
        EmailAddress.objects.create(
            user=user,
            email=user.email,
            primary=True,
            verified=True
        )

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_("Superuser must have is_staff=True"))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_("Superuser must have is_superuser=True"))
        return user


phone_regex = RegexValidator(
    regex=r'09\d{9}$',
    message=".شماره موبایل باید با 09 شروع شود و 11 رقم باشد"
)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(verbose_name="ایمیل",
                              max_length=255, unique=True)
    phonenumber = models.CharField(
        max_length=11,
        unique=True,
        validators=[phone_regex],
    )
    is_superuser = models.BooleanField(verbose_name="مدیر کل", default=False)
    is_staff = models.BooleanField(verbose_name="پشتیبان", default=False)
    is_active = models.BooleanField(
        verbose_name="فعال", default=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد", auto_now_add=True)
    updated_date = models.DateTimeField(
        verbose_name="تاریخ بروزرسانی", auto_now=True)

    objects = UserManager()

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def activate(self):
        if not self.is_active:
            self.is_active = True
            self.save(update_fields=["is_active"])

    def blacklist_user_refresh_tokens(self):
        tokens = OutstandingToken.objects.filter(
            user=self,
            blacklistedtoken__isnull=True,
        )

        for token in tokens:
            BlacklistedToken.objects.get_or_create(
                token=token,
            )

    def deactivate(self):
        if self.is_active:
            self.is_active = False
            self.save(update_fields=["is_active"])
            self.blacklist_user_refresh_tokens()

    def __str__(self):
        return f"کاربر : {self.email}"
