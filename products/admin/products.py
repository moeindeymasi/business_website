from urllib.parse import (
    urlencode,
)

from django.contrib import (
    admin,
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

from ..models.products import (
    Product,
)

from ..models.product_relations import (
    ProductImage,
    ProductVariant,
    ProductReview,
    ProductQuestion,
)

from .inlines import (
    ProductImageInline,
    ProductVariantInline,
)


# =========================================================
# Product Admin
# =========================================================

@admin.register(Product)
class ProductAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT"

    list_display = (
        "id",
        "title",
        "image_preview",
        "is_active",
        "review_count",
        "question_count",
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
        "options",
    )

    ordering = (
        "-created_date",
    )

    filter_horizontal = (
        "categories",
        "options",
    )

    inlines = (
        ProductImageInline,
        ProductVariantInline,
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
        "image_preview",
        "large_image_preview",
        "reviews_admin_link",
        "questions_admin_link",
        "review_count",
        "question_count",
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
            "گزینه های محصول",
            {
                "fields": (
                    "options",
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
            "نظرات و پرسش‌ها",
            {
                "fields": (
                    "review_count",
                    "question_count",
                    "reviews_admin_link",
                    "questions_admin_link",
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
                    "گزینه های محصول",
                    {
                        "fields": (
                            "options",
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

        image = obj.primary_image

        if not image:

            return "-"

        return format_html(
            '<img src="{}" width="80" '
            'style="border-radius:6px;">',
            image.image.url,
        )

    # =====================================================
    # Large Image Preview
    # =====================================================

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
    # Reviews Link
    # =====================================================

    @admin.display(
        description="نظرات محصول",
    )
    def reviews_admin_link(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = reverse(
            "admin:products_productreview_changelist",
        )

        query = urlencode(
            {
                "product__id__exact": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت نظرات این محصول"
            "</a>",
            url,
            query,
        )

    # =====================================================
    # Questions Link
    # =====================================================

    @admin.display(
        description="پرسش‌های محصول",
    )
    def questions_admin_link(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = reverse(
            "admin:products_productquestion_changelist",
        )

        query = urlencode(
            {
                "product__id__exact": obj.pk,
            }
        )

        return format_html(
            '<a class="button" href="{}?{}">'
            "مشاهده و مدیریت پرسش‌های این محصول"
            "</a>",
            url,
            query,
        )

    # =====================================================
    # Review Count
    # =====================================================

    @admin.display(
        description="تعداد نظرات",
        ordering="reviews__count",
    )
    def review_count(
        self,
        obj,
    ):

        return obj.reviews.count()

    # =====================================================
    # Question Count
    # =====================================================

    @admin.display(
        description="تعداد سوالات",
        ordering="questions__count",
    )
    def question_count(
        self,
        obj,
    ):

        return obj.questions.count()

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
            ProductImage._meta.verbose_name
        )

        perms_needed.discard(
            ProductVariant._meta.verbose_name
        )

        perms_needed.discard(
            ProductReview._meta.verbose_name
        )

        perms_needed.discard(
            ProductQuestion._meta.verbose_name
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
                    "products.add_product",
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
                    "products.delete_product",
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
                    "products.change_product",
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
                    "products.view_product",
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
                    "products.view_product",
                )
            )
        )
