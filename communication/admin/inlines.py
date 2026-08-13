from django.contrib import (
    admin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models.tickets import (
    TicketReply,
)


# =========================================================
# Ticket Reply Inline
# =========================================================

class TicketReplyInline(
    JalaliDateAdminMixin,
    admin.TabularInline,
):

    model = TicketReply

    extra = 0

    show_change_link = True

    fields = (
        "sender",
        "content",
        "attachment",
        "jalali_created_date",
    )

    readonly_fields = (
        "sender",
        "ticket",
        "jalali_created_date",
    )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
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
                    "communication.view_ticketreply"
                )
            )
        )
