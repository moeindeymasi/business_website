from django.contrib import (
    admin,
)

from django.shortcuts import (
    redirect,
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

from ...models.product_relations import (
    ProductQuestion,
    ProductQuestionReply,
)


# =========================================================
# Product Question
# =========================================================

@admin.register(
    ProductQuestion,
)
class ProductQuestionAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_QUESTION"

    list_display = (
        "id",
        "product",
        "user",
        "status",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "status",
        "created_at",
    )

    search_fields = (
        "content",
        "product__title",
        "user__email",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "product",
        "user",
        "content",
        "status",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
        "reply_button",
    )

    fieldsets = (
        (
            "اطلاعات سؤال",
            {
                "fields": (
                    "product",
                    "user",
                    "status",
                    "replies_count",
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
            "متن سؤال",
            {
                "fields": (
                    "content",
                )
            },
        ),
        (
            "پاسخ",
            {
                "fields": (
                    "reply_button",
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
    # Replies Count
    # =====================================================

    @admin.display(
        description="تعداد پاسخ",
    )
    def replies_count(
        self,
        obj,
    ):

        return obj.replies.count()

    # =====================================================
    # Reply Button
    # =====================================================

    @admin.display(
        description="ایجاد پاسخ",
    )
    def reply_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:

            return "-"

        url = (
            reverse(
                "admin:products_productquestionreply_add",
            )
            + f"?question={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "اضافه کردن پاسخ"
            "</a>",
            url,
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
            ProductQuestionReply._meta.verbose_name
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

        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return False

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
                    "products.view_productquestion",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False


# =========================================================
# Product Question Reply
# =========================================================

@admin.register(
    ProductQuestionReply,
)
class ProductQuestionReplyAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "PRODUCT_QUESTION_REPLY"

    list_display = (
        "id",
        "question",
        "sender",
        "created_at",
    )

    search_fields = (
        "content",
        "question__content",
        "question__product__title",
        "sender__email",
    )

    list_filter = (
        "question__product",
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "question",
                    "sender",
                )
            },
        ),
        (
            "متن پاسخ",
            {
                "fields": (
                    "content",
                )
            },
        ),
        (
            "تاریخ",
            {
                "fields": (
                    "created_at",
                )
            },
        ),
        (
            "لینک ها",
            {
                "fields": (
                    "back_to_question",
                )
            },
        ),
    )

    readonly_fields = (
        "sender",
        "created_at",
        "back_to_question",
    )

    # =====================================================
    # Question Link
    # =====================================================

    @admin.display(
        description="لینک سؤال",
    )
    def back_to_question(
        self,
        obj,
    ):

        if not obj:

            return "-"

        url = reverse(
            "admin:products_productquestion_change",
            args=[
                obj.question.pk,
            ],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به سؤال"
            "</a>",
            url,
        )

    # =====================================================
    # Add Form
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
                            "question",
                        )
                    },
                ),
                (
                    "متن پاسخ",
                    {
                        "fields": (
                            "content",
                        )
                    },
                ),
            )

        return super().get_fieldsets(
            request,
            obj,
        )

    # =====================================================
    # Initial Question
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

        question = request.GET.get(
            "question",
        )

        if question:

            initial["question"] = question

        return initial

    # =====================================================
    # Save
    # =====================================================

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):

        if not change:

            obj.sender = request.user

        super().save_model(
            request,
            obj,
            form,
            change,
        )

        if not change:

            obj.question.answer()

    # =====================================================
    # Redirect
    # =====================================================

    def response_add(
        self,
        request,
        obj,
        post_url_continue=None,
    ):

        return redirect(
            reverse(
                "admin:products_productquestion_change",
                args=[
                    obj.question.pk,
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

        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "products.add_productquestionreply",
                )
            )
        )

    def has_change_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):

        return False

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
                    "products.view_productquestionreply",
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
