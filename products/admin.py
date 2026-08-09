from django.contrib import admin
from .models import ProductCategory, Product, ProductImage
from django.urls import reverse
from django.utils.html import format_html
from django.http import HttpResponseRedirect
from common.admin.audit import AuditAdmin
from common.admin.mixins import JalaliDateAdminMixin


@admin.register(ProductCategory)
class ProductCategoryAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "PRODUCT_CATEGORY"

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


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0
    show_change_link = True

    fields = (
        "image_preview",
        "image",
        "alt",
        "is_primary",
    )

    readonly_fields = (
        "product",
        "image_preview",
    )

    @admin.display(description="پیش نمایش")
    def image_preview(self, obj):
        if obj.pk and obj.image:
            return format_html(
                '<img src="{}" width="120" style="border-radius:6px;">',
                obj.image.url,
            )
        return "-"

    def has_add_permission(self, request, obj):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Product)
class ProductAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "PRODUCT"

    list_display = (
        "id",
        'title',
        "image_preview",
        'is_active',
        'jalali_created_date',
    )
    search_fields = (
        'title',
        'short_description',
        'description',
    )
    list_filter = (
        'is_active',
        'categories',
    )
    ordering = (
        '-created_date',
    )
    inlines = (
        ProductImageInline,
    )

    readonly_fields = (
        'slug',
        'jalali_created_date',
        'jalali_updated_date',
        "image_preview",
        "large_image_preview",
        # 'add_image_button',
    )

    fieldsets = (
        ('دسته بندی', {
            'fields': (
                'categories',
            )
        }),
        ('اطلاعات', {
            'fields': (
                'slug',
                'is_active',
                "large_image_preview",
            )
        }),
        ('عنوان و متن', {
            'fields': (
                'title',
                'short_description',
                'description',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
            )
        }),
        # ("Navigation", {
        #     "fields": (
        #         "add_image_button",
        #     )
        # }),
    )

    # @admin.display(description="Add Image")
    # def add_image_button(self, obj):
    #     if not obj.pk:
    #         return "-"

    #     url = (
    #         reverse("admin:products_productimage_add")
    #         + f"?product={obj.pk}"
    #     )

    #     return format_html(
    #         '<a class="button" href="{}">Add Image</a>',
    #         url
    #     )

    # فیلد ها موقع add

    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ('دسته بندی', {
                    'fields': (
                        'categories',
                    )
                }),
                ('اطالاعات', {
                    'fields': (
                        'is_active',
                    )
                }),
                ('عنوان و متن', {
                    'fields': (
                        'title',
                        'short_description',
                        'description',
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    @admin.display(description="عکس اصلی")
    def image_preview(self, obj):
        if obj.primary_image:
            return format_html(
                '<img src="{}" width="80">',
                obj.primary_image.image.url
            )
        return "-"

    # @admin.display(description="عکس اصلی")
    # def image_preview(self, obj):
    #     image = obj.primary_image

    #     if not image:
    #         return "-"

    #     return format_html(
    #         '''
    #         <a href="{0}" target="_blank">
    #             <img src="{0}" width="80"
    #                 style="border:1px solid #ddd;border-radius:8px;">
    #         </a>
    #         ''',
    #         image.image.url,
    #     )

    @admin.display(description="عکس اصلی")
    def large_image_preview(self, obj):
        image = obj.primary_image

        if not image:
            return "-"

        return format_html(
            '''
            <a href="{0}" target="_blank">
                <img src="{0}" width="240"
                    style="border:1px solid #ddd;border-radius:8px;">
            </a>
            ''',
            image.image.url,
        )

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


@admin.register(ProductImage)
class ProductImageAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "PRODUCT_IMAGE"

    list_display = (
        "id",
        'product',
        'alt',
        'is_primary',
        'jalali_created_date',
    )
    search_fields = (
        'alt',
    )
    ordering = (
        'product__title', '-created_date',
    )
    list_filter = (
        'is_primary',
    )
    readonly_fields = (
        'jalali_created_date',
        'jalali_updated_date',
        'back_to_product',
    )

    fieldsets = (
        ('اطلاعات', {
            'fields': (
                'product',
                'image',
                'alt',
                'is_primary',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
            )
        }),
        ("لینک ها", {
            "fields": (
                "back_to_product",
            )
        }),
    )

    @admin.display(description="لینک محصول")
    def back_to_product(self, obj):
        if obj is None:
            return "-"

        url = reverse(
            "admin:products_product_change",
            args=[obj.product.pk],
        )

        return format_html(
            '<a class="button" href="{}">→ رفتن به محصول</a>',
            url,
        )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ('اطلاعات', {
                    'fields': (
                        'product',
                        'image',
                        'alt',
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)

        product = request.GET.get("product")

        if product:
            initial["product"] = product

        return initial

    def response_add(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[obj.product.pk]
            )
        )

    def response_change(self, request, obj):
        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[obj.product.pk]
            )
        )

    def delete_model(self, request, obj):
        request._product_id = obj.product_id
        super().delete_model(request, obj)

    def response_delete(self, request, obj_display, obj_id):
        return HttpResponseRedirect(
            reverse(
                "admin:products_product_change",
                args=[request._product_id],
            )
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return False
