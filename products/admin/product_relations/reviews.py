from django.contrib import (
    admin,
)

from django.contrib import (
    messages,
)

from django.shortcuts import (
    get_object_or_404,
    redirect
)

from django.urls import (
    path,
    reverse,
)

from django.utils.html import (
    format_html,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.utils.logger import (
    log_admin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from ...models.product_relations import (
    ReviewStatus,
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
        "status_badge",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "status",
        "rating",
        "created_date",
    )

    search_fields = (
        "product__title",
        "user__username",
        "user__email",
        "content",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "product",
        "user",
        "rating",
        "content",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(self, request, obj=None):

        links = ()

        if request.user.has_perm(
            "products:change_productreview"
        ):
            links += (
                "approve_reject_review_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "product",
                        "user",
                        "rating",
                        "status_badge",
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
                "متن",
                {
                    "fields": (
                        "content",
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
        ]

        if links:
            fields.append(
                (
                    "لینک‌ها",
                    {
                        "fields": links
                    },
                ),
            )

        return tuple(fields)

    # =====================================================
    # Displays
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def status_badge(
        self,
        obj,
    ):

        color_map = {
            ReviewStatus.PENDING: "orange",
            ReviewStatus.APPROVED: "green",
            ReviewStatus.REJECTED: "red",
        }

        color = color_map.get(
            obj.status,
            "black",
        )

        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display(),
        )

    # =====================================================
    # Actions
    # =====================================================

    @admin.action(
        description="علامت گذاری به عنوان تایید شده",
    )
    def mark_as_approved(
        self,
        request,
        queryset,
    ):

        for review in queryset:

            old = review.status

            review.approve()

            log_admin(
                event="REVIEW_APPROVED",
                request=request,
                user=request.user,
                object_id=review.pk,
                object_repr=str(review),
                changes={
                    "status": {
                        "old": old,
                        "new": review.status,
                    }
                },
            )

    @admin.action(
        description="علامت گذاری به عنوان رد شده",
    )
    def mark_as_rejected(
        self,
        request,
        queryset,
    ):

        for review in queryset:

            old = review.status

            review.reject()

            log_admin(
                event="REVIEW_REJECTED",
                request=request,
                user=request.user,
                object_id=review.pk,
                object_repr=str(review),
                changes={
                    "status": {
                        "old": old,
                        "new": review.status,
                    }
                },
            )

    # =====================================================
    # Rating Display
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
    # Approve Review
    # =====================================================

    def approve_review(
        self,
        request,
        review_id,
    ):

        review = get_object_or_404(
            ProductReview,
            pk=review_id,
        )

        review.approve()

        log_admin(
            event="REVIEW_APPROVED",
            request=request,
            user=request.user,
            object_id=review.pk,
            object_repr=str(review),
        )

        messages.success(
            request,
            "نظر تایید شد.",
        )

        return redirect(
            "admin:products_productreview_changelist",
        )

    # =====================================================
    # Reject Review
    # =====================================================

    def reject_review(
        self,
        request,
        review_id,
    ):

        review = get_object_or_404(
            ProductReview,
            pk=review_id,
        )

        review.reject()

        log_admin(
            event="REVIEW_REJECTED",
            request=request,
            user=request.user,
            object_id=review.pk,
            object_repr=str(review),
        )

        messages.success(
            request,
            "نظر رد شد.",
        )

        return redirect(
            "admin:products_productreview_changelist",
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(
        self,
    ):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:review_id>/approve/",
                self.admin_site.admin_view(
                    self.approve_review
                ),
                name="products_productreview_approve",
            ),
            path(
                "<int:review_id>/reject/",
                self.admin_site.admin_view(
                    self.reject_review
                ),
                name="products_productreview_reject",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت نظر",
    )
    def approve_reject_review_button(
        self,
        obj,
    ):

        approve_url = reverse(
            "admin:products_productreview_approve",
            args=[obj.pk],
        )

        reject_url = reverse(
            "admin:products_productreview_reject",
            args=[obj.pk],
        )

        if obj.status == ReviewStatus.APPROVED:

            return format_html(
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'تایید شده'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "رد کردن"
                "</a>",
                reject_url,
            )

        if obj.status == ReviewStatus.REJECTED:

            return format_html(
                '<span style="background-color:red;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'رد شده'
                '</span> | '
                '<a class="button" style="background-color:green;"'
                'href="{}">'
                "تایید کردن"
                "</a> | ",
                approve_url,
            )

        return format_html(
            '<a class="button" style="background-color:green;"'
            'href="{}">'
            "تایید"
            "</a> | "
            '<a class="button" style="background-color:red;"'
            'href="{}">'
            "رد"
            "</a>",
            approve_url,
            reject_url,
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
