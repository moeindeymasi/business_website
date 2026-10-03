from django.contrib import (
    admin,
)

from django.contrib.auth import (
    get_user_model,
)

from django.http import (
    HttpResponseRedirect,
)

from django.urls import (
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


from ..models.profiles import (
    Profile,
)


User = get_user_model()


# =========================================================
# Profile Admin
# =========================================================

@admin.register(Profile)
class ProfileAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PROFILE"

    list_display = (
        "id",
        "user",
        "large_image_preview",
        "first_name",
        "last_name",
        "jalali_created_date",
    )

    search_fields = (
        "user__username",
        "user__phonenumber",
        "user__email",
        "first_name",
        "last_name",
    )

    list_filter = (
        "user__is_staff",
        "user__is_active",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "user",
        "first_name",
        "last_name",
        "image",
        "description",
        "jalali_created_date",
        "jalali_updated_date",
        "go_to_user_button",
        "large_image_preview",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "user",
                    "first_name",
                    "last_name",
                    "large_image_preview",
                    "description",
                )
            },
        ),
        (
            "تاریخ ها",
            {
                "fields": (
                    "jalali_created_date",
                    "jalali_updated_date",
                )
            },
        ),
        (
            "لینک ها",
            {
                "fields": (
                    "go_to_user_button",
                )
            },
        ),
    )

    @admin.display(
        description="لینک کاربر",
    )
    def go_to_user_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        url = reverse(
            "admin:accounts_user_change",
            args=[obj.user.pk],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به کاربر"
            "</a>",
            url,
        )

    @admin.display(
        description="عکس پروفایل",
    )
    def large_image_preview(
        self,
        obj,
    ):

        image = obj.image

        if not image:
            return "-"

        return format_html(
            """
            <a href="{0}" target="_blank">
                <img
                    src="{0}"
                    width="240"
                    style="
                        border:1px solid #ddd;
                        border-radius:8px;
                    "
                >
            </a>
            """,
            image.url,
        )

    def response_change(
        self,
        request,
        obj,
        post_url_continue=None,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[obj.user.pk],
            )
        )

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
        self,
        request,
    ):
        return False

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
                    "accounts.view_profile"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):
        return False
