from django.contrib import admin
from .models import ContactMessage, Ticket, TicketReply, TicketStatus
from django.urls import reverse
from django.utils.html import format_html
from django.http import HttpResponseRedirect
from django.urls import path
from django.shortcuts import get_object_or_404
from django.contrib import messages
from common.admin.audit import AuditAdmin
from common.admin.mixins import JalaliDateAdminMixin
from common.utils.logger import log_admin


@admin.register(ContactMessage)
class ContactMessageAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "CONTACT_MASSAGE"

    list_display = (
        "id",
        'user',
        'subject',
        'is_read',
        'jalali_created_date',
    )
    search_fields = (
        'user',
        'subject',
        'content',
    )
    list_filter = (
        'is_read',
    )
    ordering = (
        '-created_date',
    )
    actions = (
        'mark_as_read',
        'mark_as_unread',
    )

    # چون has_change_permission => False
    # readonly_fields = (
    #     'user',
    #     'subject',
    #     'content',
    #     'is_read',
    #     'jalali_created_date',
    # )

    fieldsets = (
        ('اطلاعات', {
            'fields': (
                'user',
                'is_read',
            )
        }),
        ('موضوع و متن', {
            'fields': (
                'subject',
                'content',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
            )
        }),
    )

    @admin.action(description="علامت‌گذاری به عنوان خوانده شده")
    def mark_as_read(modeladmin, request, queryset):

        for message in queryset:

            old = message.is_read

            if old:
                continue

            message.is_read = True
            message.save(update_fields=["is_read"])

            log_admin(
                event="CONTACT_MESSAGE_READ",
                request=request,
                user=request.user,
                object_id=message.pk,
                object_repr=str(message),
                changes={
                    "is_read": {
                        "old": old,
                        "new": message.is_read,
                    }
                },
            )

    @admin.action(description="علامت‌گذاری به عنوان خوانده نشده")
    def mark_as_unread(modeladmin, request, queryset):

        for message in queryset:

            old = message.is_read

            if not old:
                continue

            message.is_read = False
            message.save(update_fields=["is_read"])

            log_admin(
                event="CONTACT_MESSAGE_UNREAD",
                request=request,
                user=request.user,
                object_id=message.pk,
                object_repr=str(message),
                changes={
                    "is_read": {
                        "old": old,
                        "new": message.is_read,
                    }
                },
            )

    def change_view(self, request, object_id, form_url="", extra_context=None):

        obj = self.get_object(
            request,
            object_id,
        )

        if obj and not obj.is_read:

            old = obj.is_read

            obj.is_read = True

            obj.save(
                update_fields=["is_read"]
            )

            log_admin(
                event="CONTACT_MESSAGE_READ",
                request=request,
                user=request.user,
                object_id=obj.pk,
                object_repr=str(obj),
                changes={
                    "is_read": {
                        "old": old,
                        "new": obj.is_read,
                    }
                },
            )

        return super().change_view(
            request,
            object_id,
            form_url,
            extra_context,
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=...):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


class TicketReplyInline(admin.TabularInline):
    model = TicketReply
    extra = 0
    show_change_link = True

    fields = (
        "sender",
        "content",
        "attachment",
        'jalali_created_date',
    )

    readonly_fields = (
        "sender",
        "ticket",
        'created_date',
    )

    # چون has_change_permission => False
    # readonly_fields = (
    #     "sender",
    #     "content",
    #     "attachment",
    # )

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (request.user.is_staff and request.user.has_perm("communication.view_ticketreply"))
        )


@admin.register(Ticket)
class TicketAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "TICKET"

    list_display = (
        "id",
        "user",
        "subject",
        "status",
        "jalali_created_date",
        # "reply_button",
    )
    search_fields = (
        "subject", "content",
    )
    list_filter = (
        "status",
    )
    ordering = (
        "-created_date",
    )
    actions = (
        'reopen',
        'close',
    )
    inlines = (
        TicketReplyInline,
    )

    # چون has_change_permission => False
    # readonly_fields = (
    #     "user",
    #     "subject",
    #     "content",
    #     "attachment",
    #     "jalali_created_date",
    #     "reply_button",
    #     "ticket_actions",
    #     "status",
    # )

    fieldsets = (
        ("اطلاعات", {
            "fields": (
                "user",
                "status",
            )
        }),
        ("موضوع و متن و پیوست", {
            "fields": (
                "subject",
                "content",
                "attachment",
            )
        }),
        ("تاریخ ها", {
            "fields": (
                "jalali_created_date",
            )
        }),
        ("لینک ها", {
            "fields": (
                "reply_button",
                "ticket_actions",
            )
        }),
    )

    @admin.action(description="دوباره باز کردن")
    def reopen(modeladmin, request, queryset):

        for ticket in queryset:

            old = ticket.status

            ticket.reopen()

            log_admin(
                event="TICKET_REOPENED",
                request=request,
                user=request.user,
                object_id=ticket.pk,
                object_repr=str(ticket),
                changes={
                    "status": {
                        "old": old,
                        "new": ticket.status,
                    }
                },
            )

    @admin.action(description="بستن")
    def close(modeladmin, request, queryset):

        for ticket in queryset:

            old = ticket.status

            ticket.close()

            log_admin(
                event="TICKET_CLOSED",
                request=request,
                user=request.user,
                object_id=ticket.pk,
                object_repr=str(ticket),
                changes={
                    "status": {
                        "old": old,
                        "new": ticket.status,
                    }
                },
            )

    @admin.display(description="لینک ایجاد کردن تیکت پاسخ")
    def reply_button(self, obj):
        if not obj.pk:
            return "-"

        url = (
            reverse("admin:communication_ticketreply_add")
            + f"?ticket={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">اضافه کردن تیکت پاسخ</a>',
            url
        )

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/close/",
                self.admin_site.admin_view(self.close_ticket),
                name="communication_ticket_close",
            ),
            path(
                "<int:ticket_id>/reopen/",
                self.admin_site.admin_view(self.reopen_ticket),
                name="communication_ticket_reopen",
            ),
        ]

        return custom_urls + urls

    def close_ticket(self, request, pk):
        ticket = get_object_or_404(
            Ticket,
            pk=pk,
        )

        old = ticket.status

        ticket.close()

        log_admin(
            event="TICKET_CLOSED",
            request=request,
            user=request.user,
            object_id=ticket.pk,
            object_repr=str(ticket),
            changes={
                "status": {
                    "old": old,
                    "new": ticket.status,
                }
            },
        )

        messages.success(
            request,
            "تیکت با موفقیت بسته شد."
        )

        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[ticket.pk],
            )
        )

    def reopen_ticket(self, request, ticket_id):

        ticket = get_object_or_404(
            Ticket,
            pk=ticket_id,
        )

        old = ticket.status

        ticket.reopen()

        log_admin(
            event="TICKET_REOPENED",
            request=request,
            user=request.user,
            object_id=ticket.pk,
            object_repr=str(ticket),
            changes={
                "status": {
                    "old": old,
                    "new": ticket.status,
                }
            },
        )

        messages.success(
            request,
            "تیکت دوباره باز شد."
        )

        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[ticket.pk],
            )
        )

    @admin.display(description="مدیریت تیکت")
    def ticket_actions(self, obj):
        if obj.status == TicketStatus.CLOSED:
            url = reverse(
                "admin:communication_ticket_reopen",
                args=[obj.pk],
            )

            return format_html(
                '<a class="button" href="{}">باز کردن تیکت</a>',
                url,
            )

        url = reverse(
            "admin:communication_ticket_close",
            args=[obj.pk],
        )

        return format_html(
            '<a class="button" href="{}">بستن تیکت</a>',
            url,
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        # return request.user.is_superuser
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (request.user.is_staff and request.user.has_perm("communication.view_ticket"))
        )

    def has_module_permission(self, request):
        return (
            request.user.is_superuser
            or (request.user.is_staff and request.user.has_perm("communication.view_ticket"))
        )


@admin.register(TicketReply)
class TicketReplyAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "TICKET_REPLY"

    list_display = (
        "id",
        "ticket",
        "sender",
        'jalali_created_date',
    )
    search_fields = (
        "content",
    )
    ordering = (
        "-created_date",
    )

    # چون has_change_permission => False
    # readonly_fields = (
    #     'sender',
    #     'jalali_created_date',
    #     "back_to_ticket",
    # )

    fieldsets = (
        ('اطلاعات', {
            'fields': (
                'sender', 'ticket',
            )
        }),
        ('متن و پیوست', {
            'fields': (
                'content', 'attachment',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
            )
        }),
        ("لینک ها", {
            "fields": (
                "back_to_ticket",
            )
        }),
    )

    @admin.display(description="لینک تیکت")
    def back_to_ticket(self, obj):
        if obj is None:
            return "-"

        url = reverse(
            "admin:communication_ticket_change",
            args=[obj.ticket.pk],
        )

        return format_html(
            '<a class="button" href="{}">→ رفتن به تیکت</a>',
            url,
        )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ('اطلاعات', {
                    'fields': (
                        'ticket',
                    )
                }),
                ('متن و پیوست', {
                    'fields': (
                        'content',
                        'attachment',
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)

        ticket = request.GET.get("ticket")

        if ticket:
            initial["ticket"] = ticket

        return initial

    # def save_model(self, request, obj, form, change):
    #     if not change:
    #         obj.sender = request.user
    #         if obj.ticket.status == TicketStatus.CLOSED:
    #             raise ValidationError("این تیکت بسته شده است.")

    #         if obj.ticket.status != TicketStatus.CLOSED:
    #             obj.ticket.status = TicketStatus.ANSWERED
    #             obj.ticket.save(update_fields=["status"])

    #     super().save_model(request, obj, form, change)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.sender = request.user

            super().save_model(request, obj, form, change)

            obj.ticket.answer()

    def response_add(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[obj.ticket.pk]
            )
        )

    def has_add_permission(self, request):
        return (
            request.user.is_superuser
            or (request.user.is_staff and request.user.has_perm("communication.add_ticketreply"))
        )

    def has_delete_permission(self, request, obj=None):
        # return request.user.is_superuser
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or (request.user.is_staff and request.user.has_perm("communication.view_ticketreply"))
        )

    def has_module_permission(self, request):
        return False
