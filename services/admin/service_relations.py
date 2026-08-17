from django.contrib import (
    admin,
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

from ..models.service_relations import (
    ServiceImage,
)


# =========================================================
# Service Image
# =========================================================

@admin.register(ServiceImage)
class ServiceImageAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "SERVICE_IMAGE"

    list_display = (
        "id",
        "service",
        "alt",
        "is_primary",
        "jalali_created_date",
    )

    search_fields = (
        "alt",
    )

    ordering = (
        "service__title",
        "-created_date",
    )

    list_filter = (
        "is_primary",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
        "back_to_service_button",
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
                            "service",
                            "image",
                            "alt",
                            "is_primary",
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
                            "back_to_service_button",
                        )
                    },
                ),
            )

        return (
            (
                "اطلاعات",
                {
                    "fields": (
                        "service",
                        "image",
                        "alt",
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

        service = request.GET.get(
            "service"
        )

        if service:

            initial["service"] = service

        return initial

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک سرویس",
    )
    def back_to_service_button(
        self,
        obj,
    ):

        if obj is None:

            return "-"

        url = reverse(
            "admin:services_service_change",
            args=[
                obj.service.pk,
            ],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به سرویس"
            "</a>",
            url,
        )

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
                "admin:services_service_change",
                args=[
                    obj.service.pk,
                ],
            )
        )

    def response_change(
        self,
        request,
        obj,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:services_service_change",
                args=[
                    obj.service.pk,
                ],
            )
        )

    def delete_model(
        self,
        request,
        obj,
    ):

        request._service_id = (
            obj.service_id
        )

        super().delete_model(
            request,
            obj,
        )

    def response_delete(
        self,
        request,
        obj_display,
        obj_id,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:services_service_change",
                args=[
                    request._service_id,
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

        return False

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
                    "services.view_serviceimage"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
