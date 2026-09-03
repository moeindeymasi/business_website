from django.contrib import (
    admin,
)

from django.utils.html import (
    format_html,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models.service_relations import (
    ServiceImage,
)


# =========================================================
# Service Image Inline
# =========================================================


class ServiceImageInline(
    JalaliDateAdminMixin,
    admin.TabularInline,
):

    model = ServiceImage

    extra = 0

    show_change_link = True

    fields = (
        "image_preview",
        "image",
        "alt",
        "display_is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    readonly_fields = (
        "service",
        "image_preview",
        "display_is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    # =====================================================
    # Is_primary Display
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_primary(
        self,
        obj,
    ):

        if obj.is_primary:

            return format_html(
                '<span style="color: green; font-weight: bold;">عکس اصلی</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: orange;">عکس معمولی</span>'
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="پیش نمایش",
    )
    def image_preview(
        self,
        obj,
    ):

        if obj.pk and obj.image:

            return format_html(
                '<img src="{}" width="120" '
                'style="border-radius:6px;">',
                obj.image.url,
            )

        return "-"

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
        obj,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "services.add_serviceimage"
                )
            )
        )

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "services.delete_serviceimage"
                )
            )
        )

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "services.change_serviceimage"
                )
            )
        )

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
                    "services.view_service"
                )
            )
        )
