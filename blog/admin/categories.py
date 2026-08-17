from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ..models.categories import (
    PostCategory,
)


# =========================================================
# Post Category Admin
# =========================================================

@admin.register(PostCategory)
class PostCategoryAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "POST_CATEGORY"

    list_display = (
        "id",
        "name",
        "slug",
    )

    search_fields = (
        "name",
        "slug",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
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
                            "name",
                            "slug",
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
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "name",
                    )
                },
            ),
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
                    "blog.add_postcategory"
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
                    "blog.delete_postcategory"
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
                    "blog.change_postcategory"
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
                    "blog.view_postcategory"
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
                    "blog.view_postcategory"
                )
            )
        )
