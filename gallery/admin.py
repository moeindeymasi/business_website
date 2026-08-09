from django.contrib import admin
from .models import GalleryCategory, GalleryImage
from django.utils.html import format_html
from common.admin.audit import AuditAdmin
from common.admin.mixins import JalaliDateAdminMixin


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "GALLERY_CATEGORY"

    list_display = (
        "id",
        'name',
        'slug'
    )
    search_fields = (
        'name',
        'slug'
    )
    ordering = (
        'name',
    )

    readonly_fields = (
        'slug',
        'jalali_created_date',
        'jalali_updated_date',
    )

    fieldsets = (
        ('اطلاعات', {
            'fields': (
                'name',
                'slug',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
            )
        }),
    )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ('اطلاعات', {
                    'fields': (
                        'name',
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(GalleryImage)
class GalleryImageAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "GALLERY_IMAGE"

    list_display = (
        "id",
        'alt',
        'image_preview',
        'is_active',
        'jalali_created_date',
    )
    search_fields = (
        'alt',
    )
    ordering = (
        '-created_date',
    )
    list_filter = (
        'is_active',
        'categories',
    )
    readonly_fields = (
        'jalali_created_date',
        'jalali_updated_date',
        'image_preview',
        'large_image_preview',
    )

    fieldsets = (
        ('دسته بندی', {
            'fields': (
                'categories',
            )
        }),
        ('اطلاعات', {
            'fields': (
                'large_image_preview',
                'image',
                'alt',
                'is_active',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
            )
        }),
    )

    @admin.display(description="عکس")
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80">',
                obj.image.url
            )
        return "-"

    @admin.display(description="پیش نمایش")
    def large_image_preview(self, obj):
        image = obj.image

        if not image:
            return "-"

        return format_html(
            '''
            <a href="{0}" target="_blank">
                <img src="{0}" width="240"
                    style="border:1px solid #ddd;border-radius:8px;">
            </a>
            ''',
            image.url,
        )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ('دسته بندی', {
                    'fields': (
                        'categories',
                    )
                }),
                ('اطلاعات', {
                    'fields': (
                        'image',
                        'alt',
                        'is_active',
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser
