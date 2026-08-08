from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

User = get_user_model()


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE
    )
    first_name = models.CharField(
        verbose_name="نام", max_length=250, blank=True, null=True)
    last_name = models.CharField(
        verbose_name="نام خانوادگی", max_length=250, blank=True, null=True)
    image = models.ImageField(
        verbose_name="عکس",
        upload_to='accounts/avatars/',
        null=True,
        blank=True
    )
    description = models.TextField(
        verbose_name="توضیحات", blank=True, null=True)
    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد", auto_now_add=True)
    updated_date = models.DateTimeField(
        verbose_name="تاریخ بروزرسانی", auto_now=True)

    class Meta:
        verbose_name = "پروفایل"
        verbose_name_plural = "پروفایل ها"

    def __str__(self):
        return f"پروفایل : {self.user.email}"


@receiver(post_save, sender=User)
def save_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
