from django.contrib.auth import (
    get_user_model,
)

from django.db import (
    models,
)

User = get_user_model()


# =========================================================
# Contact Message
# =========================================================

class ContactMessage(
    models.Model,
):

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.SET_NULL,
        null=True,
        related_name="contact_messages",
    )

    subject = models.CharField(
        verbose_name="موضوع",
        max_length=200,
    )

    content = models.TextField(
        verbose_name="متن",
    )

    is_read = models.BooleanField(
        verbose_name="خوانده شده",
        default=False,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    class Meta:

        verbose_name = (
            "پیام کاربر"
        )

        verbose_name_plural = (
            "پیام های کاربران"
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"پیام کاربر #{self.id}: "
            f"{self.subject}"
        )
