from django.contrib import (
    admin,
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

from ..models.contact_messages import (
    ContactMessage,
)

from django.utils.html import (
    format_html,
)


# =========================================================
# Contact Message
# =========================================================

@admin.register(ContactMessage)
class ContactMessageAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "CONTACT_MESSAGE"

    list_display = (
        "id",
        "user",
        "subject",
        "display_is_read",
        "jalali_created_date",
    )

    search_fields = (
        "subject",
        "content",
    )

    list_filter = (
        "is_read",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "display_is_read",
        "jalali_created_date",
    )

    actions = (
        "mark_as_read",
        "mark_as_unread",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "user",
                    "display_is_read",
                )
            },
        ),
        (
            "موضوع و متن",
            {
                "fields": (
                    "subject",
                    "content",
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
    )

    # =====================================================
    # Displays
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_read(
        self,
        obj,
    ):

        if obj.is_read:

            return format_html(
                '<span style="color: green; font-weight: bold;">خوانده شده</span>'
            )

        return format_html(
            '<span style="color: orange; font-weight: bold;">خوانده نشده</span>'
        )

    # =====================================================
    # Actions
    # =====================================================

    @admin.action(
        description="علامت‌گذاری به عنوان خوانده شده",
    )
    def mark_as_read(
        self,
        request,
        queryset,
    ):

        for message in queryset:

            old = message.is_read

            if old:
                continue

            message.is_read = True

            message.save(
                update_fields=[
                    "is_read",
                ]
            )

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

    @admin.action(
        description="علامت‌گذاری به عنوان خوانده نشده",
    )
    def mark_as_unread(
        self,
        request,
        queryset,
    ):

        for message in queryset:

            old = message.is_read

            if not old:
                continue

            message.is_read = False

            message.save(
                update_fields=[
                    "is_read",
                ]
            )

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

    # =====================================================
    # Change View
    # =====================================================

    def change_view(
        self,
        request,
        object_id,
        form_url="",
        extra_context=None,
    ):

        obj = self.get_object(
            request,
            object_id,
        )

        if obj and not obj.is_read:

            old = obj.is_read

            obj.is_read = True

            obj.save(
                update_fields=[
                    "is_read",
                ]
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

        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):

        return request.user.is_superuser
