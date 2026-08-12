from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html

from common.admin.audit import AuditAdmin
from common.mixins.admin import JalaliDateAdminMixin

from .models import (
    Service,
    ServiceCategory,
    ServiceImage,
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
        "is_primary",
        "jalali_created_date",
        "jalali_updated_date",
    )

    readonly_fields = (
        "service",
        "image_preview",
        "jalali_created_date",
        "jalali_updated_date",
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
                    "services.view_serviceimage"
                )
            )
        )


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
        "is_active",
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
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
    )

    fieldsets = (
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
                    "is_active",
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
                            "is_active",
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

        return super().get_fieldsets(
            request,
            obj,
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
        "back_to_service",
    )

    fieldsets = (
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
                    "back_to_service",
                )
            },
        ),
    )

    # =====================================================
    # Service Link
    # =====================================================

    @admin.display(
        description="لینک سرویس",
    )
    def back_to_service(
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
                            "service",
                            "image",
                            "alt",
                        )
                    },
                ),
            )

        return super().get_fieldsets(
            request,
            obj,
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
