from django.contrib import (
    admin,
)

from django.contrib import (
    messages,
)

from django.http import (
    HttpResponseRedirect,
)

from django.shortcuts import (
    get_object_or_404,
)

from django.urls import (
    path,
    reverse,
)

from django.utils.html import (
    format_html,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from common.utils.logger import (
    log_admin,
)

from ..models.tickets import (
    Ticket,
    TicketReply,
    TicketStatus,
)

from .inlines import (
    TicketReplyInline,
)


# =========================================================
# Ticket
# =========================================================

@admin.register(Ticket)
class TicketAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "TICKET"

    list_display = (
        "id",
        "user",
        "subject",
        "status_badge",
        "jalali_created_date",
    )

    search_fields = (
        "subject",
        "content",
    )

    list_filter = (
        "status",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "reply_button",
        "reopen_close_ticket_button",
        "status_badge",
        "jalali_created_date",
    )

    actions = (
        "reopen",
        "close",
    )

    inlines = (
        TicketReplyInline,
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(self, request, obj=None):

        links = ()

        if request.user.has_perm(
            "communication.add_ticketreply"
        ):
            links += (
                "reply_button",
            )

        if request.user.has_perm(
            "communication.change_ticket"
        ):
            links += (
                "reopen_close_ticket_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "user",
                        "status_badge",
                    )
                },
            ),
            (
                "موضوع و متن و پیوست",
                {
                    "fields": (
                        "subject",
                        "content",
                        "attachment",
                    )
                },
            ),
            (
                "تاریخ ها",
                {
                    "fields": (
                        "jalali_created_date",
                    )
                },
            ),
        ]

        if links:
            fields.append(
                (
                    "لینک ها",
                    {
                        "fields": links
                    },
                ),
            )

        return tuple(fields)

    # =====================================================
    # Displays
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            TicketStatus.OPEN: "orange",
            TicketStatus.REOPENED: "orange",
            TicketStatus.WAITING_ADMIN: "darkcyan",
            TicketStatus.CLOSED: "red",
            TicketStatus.ANSWERED: "green",
        }

        color = color_map.get(
            obj.status,
            "black",
        )

        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display(),
        )

    # =====================================================
    # Actions
    # =====================================================

    @admin.action(
        description="دوباره باز کردن",
    )
    def reopen(
        self,
        request,
        queryset,
    ):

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

    @admin.action(
        description="بستن",
    )
    def close(
        self,
        request,
        queryset,
    ):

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

    # =====================================================
    # Close Ticket
    # =====================================================

    def close_ticket(
        self,
        request,
        pk,
    ):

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
            "تیکت با موفقیت بسته شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[
                    ticket.pk,
                ],
            )
        )

    # =====================================================
    # Reopen Ticket
    # =====================================================

    def reopen_ticket(
        self,
        request,
        ticket_id,
    ):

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
            "تیکت دوباره باز شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[
                    ticket.pk,
                ],
            )
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/close/",
                self.admin_site.admin_view(
                    self.close_ticket
                ),
                name="communication_ticket_close",
            ),
            path(
                "<int:ticket_id>/reopen/",
                self.admin_site.admin_view(
                    self.reopen_ticket
                ),
                name="communication_ticket_reopen",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک ایجاد کردن تیکت پاسخ",
    )
    def reply_button(
        self,
        obj,
    ):

        if not obj.pk:
            return "-"

        url = (
            reverse(
                "admin:communication_ticketreply_add"
            )
            + f"?ticket={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "اضافه کردن تیکت پاسخ"
            "</a>",
            url,
        )

    @admin.display(
        description="مدیریت تیکت",
    )
    def reopen_close_ticket_button(
        self,
        obj,
    ):

        if obj.status == TicketStatus.CLOSED:

            url = reverse(
                "admin:communication_ticket_reopen",
                args=[
                    obj.pk,
                ],
            )

            return format_html(
                '<span style="background-color:red;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'بسته'
                '</span> | '
                '<a class="button" style="background-color:green;"'
                'href="{}">'
                "باز کردن تیکت"
                "</a>",
                url,
            )

        url = reverse(
            "admin:communication_ticket_close",
            args=[
                obj.pk,
            ],
        )

        return format_html(
            '<span style="background-color:green;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'باز'
            '</span> | '
            '<a class="button" style="background-color:red;"'
            'href="{}">'
            "یستن تیکت"
            "</a>",
            url,
        )

    # =====================================================
    # Delete Dependencies
    # =====================================================

    def get_deleted_objects(
        self,
        objs,
        request,
    ):

        (
            deleted_objects,
            model_count,
            perms_needed,
            protected,
        ) = super().get_deleted_objects(
            objs,
            request,
        )

        perms_needed.discard(
            TicketReply._meta.verbose_name
        )

        return (
            deleted_objects,
            model_count,
            perms_needed,
            protected,
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "communication.view_ticket"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "communication.view_ticket"
                )
            )
        )


# =========================================================
# Ticket Reply
# =========================================================

@admin.register(TicketReply)
class TicketReplyAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "TICKET_REPLY"

    list_display = (
        "id",
        "ticket",
        "sender",
        "jalali_created_date",
    )

    search_fields = (
        "content",
    )

    readonly_fields = (
        "jalali_created_date",
        "back_to_ticket_button",
    )

    ordering = (
        "-created_date",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj:

            return (
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "sender",
                            "ticket",
                        )
                    },
                ),
                (
                    "متن و پیوست",
                    {
                        "fields": (
                            "content",
                            "attachment",
                        )
                    },
                ),
                (
                    "تاریخ ها",
                    {
                        "fields": (
                            "jalali_created_date",
                        )
                    },
                ),
                (
                    "لینک ها",
                    {
                        "fields": (
                            "back_to_ticket_button",
                        )
                    },
                ),
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "ticket",
                    )
                },
            ),
            (
                "متن و پیوست",
                {
                    "fields": (
                        "content",
                        "attachment",
                    )
                },
            ),
        )

    # =====================================================
    # Initial Data
    # =====================================================

    def get_changeform_initial_data(
        self,
        request,
    ):

        initial = (
            super()
            .get_changeform_initial_data(
                request,
            )
        )

        ticket = request.GET.get(
            "ticket"
        )

        if ticket:
            initial["ticket"] = ticket

        return initial

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک تیکت",
    )
    def back_to_ticket_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        url = reverse(
            "admin:communication_ticket_change",
            args=[
                obj.ticket.pk,
            ],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به تیکت"
            "</a>",
            url,
        )

    # =====================================================
    # Save
    # =====================================================

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):

        if not change:

            obj.sender = request.user

            super().save_model(
                request,
                obj,
                form,
                change,
            )

            obj.ticket.answer()

    # =====================================================
    # Redirect
    # =====================================================

    def response_add(
        self,
        request,
        obj,
        post_url_continue=None,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:communication_ticket_change",
                args=[
                    obj.ticket.pk,
                ],
            )
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "communication.add_ticketreply"
                )
            )
        )

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "communication.view_ticketreply"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
