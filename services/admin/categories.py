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
    ServiceCategory,
)

# =========================================================
# Service Category
# =========================================================


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "SERVICE_CATEGORY"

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

    fieldsets = (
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

    # =====================================================
    # Fields on Add
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj is None:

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

        return super().get_fieldsets(
            request,
            obj,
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
                    "services.add_servicecategory"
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
                    "services.delete_servicecategory"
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
                    "services.change_servicecategory"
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
                    "services.view_servicecategory"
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
                    "services.view_servicecategory"
                )
            )
        )
