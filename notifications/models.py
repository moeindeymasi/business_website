from django.contrib.auth import (
    get_user_model,
)

from django.db import (
    models,
)


User = get_user_model()


# =========================================================
# SMS Log
# =========================================================

class SMSLog(
    models.Model,
):

    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="sent_sms_logs",
        verbose_name="ارسال کننده",
    )

    message = models.TextField(
        verbose_name="متن پیام",
    )

    recipients_count = models.PositiveIntegerField(
        default=0,
        verbose_name="تعداد گیرندگان",
    )

    success_count = models.PositiveIntegerField(
        default=0,
        verbose_name="ارسال موفق",
    )

    failed_count = models.PositiveIntegerField(
        default=0,
        verbose_name="ارسال ناموفق",
    )

    created_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="زمان ارسال",
    )

    class Meta:

        ordering = [
            "-created_date",
        ]

        verbose_name = (
            "گزارش پیامک"
        )

        verbose_name_plural = (
            "گزارش پیامک‌ها"
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"SMS #{self.pk}"
        )


# =========================================================
# SMS Log Item
# =========================================================

class SMSLogItem(
    models.Model,
):

    log = models.ForeignKey(
        SMSLog,
        on_delete=models.CASCADE,
        related_name="items",
    )

    phone = models.CharField(
        max_length=20,
        verbose_name="شماره",
    )

    success = models.BooleanField(
        default=False,
        verbose_name="موفق",
    )

    provider_message_id = models.CharField(
        max_length=255,
        blank=True,
    )

    error = models.TextField(
        blank=True,
    )

    class Meta:

        verbose_name = (
            "جزئیات پیامک"
        )

        verbose_name_plural = (
            "جزئیات پیامک‌ها"
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return self.phone
