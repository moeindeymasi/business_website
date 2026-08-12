from django.contrib.auth import (
    get_user_model,
)

from django.core.exceptions import (
    ValidationError,
)

from django.db import models

from django.urls import (
    reverse,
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

    def __str__(self):

        return (
            f"پیام کاربر #{self.id}: "
            f"{self.subject}"
        )


# =========================================================
# Ticket Status
# =========================================================

class TicketStatus(
    models.TextChoices,
):

    OPEN = (
        "open",
        "باز",
    )

    ANSWERED = (
        "answered",
        "پاسخ داده شده",
    )

    WAITING_ADMIN = (
        "waiting_admin",
        "در انتظار پشتیبان",
    )

    CLOSED = (
        "closed",
        "بسته شده",
    )

    REOPENED = (
        "reopened",
        "دوباره باز شده",
    )


# =========================================================
# Ticket
# =========================================================

class Ticket(
    models.Model,
):

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.CASCADE,
        related_name="tickets",
    )

    subject = models.CharField(
        verbose_name="موضوع",
        max_length=200,
    )

    content = models.TextField(
        verbose_name="متن",
    )

    attachment = models.FileField(
        verbose_name="پیوست",
        upload_to="tickets/attachments/",
        blank=True,
        null=True,
    )

    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    class Meta:

        verbose_name = "تیکت"

        verbose_name_plural = (
            "تیکت ها"
        )

    # =====================================================
    # Status Methods
    # =====================================================

    def close(self):

        if self.status != TicketStatus.CLOSED:

            self.status = (
                TicketStatus.CLOSED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    def reopen(self):

        if self.status == TicketStatus.CLOSED:

            self.status = (
                TicketStatus.REOPENED
            )

            self.save(
                update_fields=[
                    "status",
                ]
            )

    def answer(self):

        self.status = (
            TicketStatus.ANSWERED
        )

        self.save(
            update_fields=[
                "status",
            ]
        )

    def wait_for_admin(self):

        self.status = (
            TicketStatus.WAITING_ADMIN
        )

        self.save(
            update_fields=[
                "status",
            ]
        )

    # =====================================================
    # URL
    # =====================================================

    def get_absolute_url(self):

        return reverse(
            "ticket-detail",
            kwargs={
                "pk": self.pk,
            },
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"تیکت #{self.id}: "
            f"{self.subject}"
        )


# =========================================================
# Ticket Reply
# =========================================================

class TicketReply(
    models.Model,
):

    sender = models.ForeignKey(
        User,
        verbose_name="فرستنده",
        on_delete=models.SET_NULL,
        null=True,
        related_name="ticket_replies",
    )

    ticket = models.ForeignKey(
        Ticket,
        verbose_name="تیکت",
        on_delete=models.CASCADE,
        related_name="replies",
    )

    content = models.TextField(
        verbose_name="متن",
    )

    attachment = models.FileField(
        verbose_name="پیوست",
        upload_to="tickets/attachments/",
        blank=True,
        null=True,
    )

    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد",
        auto_now_add=True,
    )

    class Meta:

        verbose_name = (
            "تیکت پاسخ"
        )

        verbose_name_plural = (
            "تیکت های پاسخ"
        )

    # =====================================================
    # Validation
    # =====================================================

    def clean(self):

        if (
            self.ticket
            and self.ticket.status
            == TicketStatus.CLOSED
        ):

            raise ValidationError(
                ".این تیکت بسته شده است"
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
    # String
    # =====================================================

    def __str__(self):

        return (
            f"پاسخ #{self.id} "
            f"برای تیکت #{self.ticket.id}"
        )
