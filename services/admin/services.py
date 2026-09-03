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
    reverse,
    path,
)

from common.utils.logger import (
    log_admin,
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

from ..models.services import (
    Service,
)

from ..models.service_relations import (
    ServiceImage,
)

from .inlines import ServiceImageInline

# =========================================================
# Service
# =========================================================


@admin.register(Service)
class ServiceAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "SERVICE"

    list_display = (
        "id",
        "title",
        "image_preview",
        "display_is_active",
        "jalali_created_date",
    )

    search_fields = (
        "title",
        "short_description",
        "description",
    )

    list_filter = (
        "is_active",
        "categories",
    )

    ordering = (
        "-created_date",
    )

    filter_horizontal = (
        "categories",
    )

    inlines = (
        ServiceImageInline,
    )

    readonly_fields = (
        "slug",
        "display_is_active",
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
        "activate_deactivate_service_button",
    )

    # =====================================================
    # Fields on Add
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        if obj:

            links = ()

            if request.user.has_perm(
                "services.change_service"
            ):
                links += (
                    "activate_deactivate_service_button",
                )

            fields = [
                (
                    "دسته بندی",
                    {
                        "fields": (
                            "categories",
                        )
                    },
                ),
                (
                    "اطلاعات",
                    {
                        "fields": (
                            "slug",
                            "display_is_active",
                            "large_image_preview",
                        )
                    },
                ),
                (
                    "عنوان و متن",
                    {
                        "fields": (
                            "title",
                            "short_description",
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

        return (
            (
                "دسته بندی",
                {
                    "fields": (
                        "categories",
                    )
                },
            ),
            (
                "اطلاعات",
                {
                    "fields": (
                        "display_is_active",
                    )
                },
            ),
            (
                "عنوان و متن",
                {
                    "fields": (
                        "title",
                        "short_description",
                        "description",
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
    def display_is_active(
        self,
        obj,
    ):

        if obj.is_active:

            return format_html(
                '<span style="color: green; font-weight: bold;">فعال</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: bold;">غیر فعال</span>'
        )

    # =====================================================
    # Activate Service
    # =====================================================

    def activate_service(
        self,
        request,
        pk,
    ):

        service = get_object_or_404(
            Service,
            pk=pk,
        )

        old = service.is_active

        service.activate()

        log_admin(
            event="SERVICE_ACTIVATED",
            request=request,
            user=request.user,
            object_id=service.pk,
            object_repr=str(service),
            changes={
                "is_active": {
                    "old": old,
                    "new": service.is_active,
                }
            },
        )

        messages.success(
            request,
            "سرویس با موفقیت فعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:services_service_change",
                args=[service.pk],
            )
        )

    # =====================================================
    # Deactivate Service
    # =====================================================

    def deactivate_service(
        self,
        request,
        pk,
    ):

        service = get_object_or_404(
            Service,
            pk=pk,
        )

        old = service.is_active

        service.deactivate()

        log_admin(
            event="SERVICE_DEACTIVATED",
            request=request,
            user=request.user,
            object_id=service.pk,
            object_repr=str(service),
            changes={
                "is_active": {
                    "old": old,
                    "new": service.is_active,
                }
            },
        )

        messages.success(
            request,
            "سرویس با موفقیت غیرفعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:services_service_change",
                args=[service.pk],
            )
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/activate/",
                self.admin_site.admin_view(
                    self.activate_service
                ),
                name="services_service_activate",
            ),
            path(
                "<int:pk>/deactivate/",
                self.admin_site.admin_view(
                    self.deactivate_service
                ),
                name="services_service_deactivate",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت سرویس",
    )
    def activate_deactivate_service_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        if obj.is_active:

            url = reverse(
                "admin:services_service_deactivate",
                args=[obj.pk],
            )

            return format_html(
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'فعال'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "غیر فعال کردن سرویس"
                "</a>",
                url,
            )

        url = reverse(
            "admin:services_service_activate",
            args=[obj.pk],
        )

        return format_html(
            '<span style="background-color:red;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'غیر فعال'
            '</span> | '
            '<a class="button" style="background-color:green;"'
            'href="{}">'
            "فعال کردن سرویس"
            "</a>",
            url,
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="عکس اصلی",
    )
    def image_preview(
        self,
        obj,
    ):

        if obj.primary_image:

            return format_html(
                '<img src="{}" width="80">',
                obj.primary_image.image.url,
            )

        return "-"

    @admin.display(
        description="عکس اصلی",
    )
    def large_image_preview(
        self,
        obj,
    ):

        image = obj.primary_image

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
            image.image.url,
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
            ServiceImage._meta.verbose_name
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

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "services.add_service"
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
                    "services.delete_service"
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
                    "services.change_service"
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

    def has_module_permission(
        self,
        request,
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
