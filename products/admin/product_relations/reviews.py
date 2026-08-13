from django.contrib import (
    admin,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ...models.product_relations import (
    ProductReview,
)

# =========================================================
# Product Review
# =========================================================


@admin.register(ProductReview)
class ProductReviewAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_REVIEW"

    list_display = (
        "id",
        "product",
        "user",
        "rating_display",
        "is_approved",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "is_approved",
        "rating",
        "created_at",
    )

    search_fields = (
        "product__title",
        "user__email",
        "comment",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "product",
        "user",
        "rating",
        "comment",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
    )

    list_editable = (
        "is_approved",
    )

    fieldsets = (
        (
            "اطلاعات نظر",
            {
                "fields": (
                    "product",
                    "user",
                    "rating",
                    "comment",
                )
            },
        ),
        (
            "واکنش‌ها",
            {
                "fields": (
                    "like_count",
                    "dislike_count",
                )
            },
        ),
        (
            "وضعیت",
            {
                "fields": (
                    "is_approved",
                )
            },
        ),
        (
            "تاریخ‌ها",
            {
                "fields": (
                    "jalali_created_date",
                    "jalali_updated_date",
                )
            },
        ),
    )

    # =====================================================
    # Rating
    # =====================================================

    @admin.display(
        description="امتیاز",
        ordering="rating",
    )
    def rating_display(
        self,
        obj,
    ):

        return (
            f"{obj.rating} / 5"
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

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "products.change_productreview",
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
                    "products.view_productreview",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
