from django.contrib import (
    admin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from common.admin.audit import (
    AuditAdmin,
)

from django.utils.html import (
    format_html,
)

from .models import (
    GalleryCategory,
    GalleryImage,
)

# =========================================================
# Gallery Category
# =========================================================


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "GALLERY_CATEGORY"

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
                    "gallery.add_gallerycategory"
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
                    "gallery.delete_gallerycategory"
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
                    "gallery.change_gallerycategory"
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
                    "gallery.view_gallerycategory"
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
                    "gallery.view_gallerycategory"
                )
            )
        )


# =========================================================
# Gallery Image
# =========================================================

@admin.register(GalleryImage)
class GalleryImageAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "GALLERY_IMAGE"

    list_display = (
        "id",
        "alt",
        "image_preview",
        "is_active",
        "jalali_created_date",
    )

    search_fields = (
        "alt",
    )

    ordering = (
        "-created_date",
    )

    filter_horizontal = (
        "categories",
    )

    list_filter = (
        "is_active",
        "categories",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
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
                            "large_image_preview",
                            "image",
                            "alt",
                            "is_active",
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
                        "image",
                        "alt",
                        "is_active",
                    )
                },
            ),
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="عکس",
    )
    def image_preview(
        self,
        obj,
    ):

        if obj.image:

            return format_html(
                '<img src="{}" width="80">',
                obj.image.url,
            )

        return "-"

    @admin.display(
        description="پیش نمایش",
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
                    "gallery.add_galleryimage"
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
                    "gallery.delete_galleryimage"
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
                    "gallery.change_galleryimage"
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
                    "gallery.view_galleryimage"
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
                    "gallery.view_galleryimage"
                )
            )
        )
