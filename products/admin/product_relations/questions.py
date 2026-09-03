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
    ProductQuestionStatus,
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
        "status_badge",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
    )

    list_filter = (
        "product",
        "status",
        "created_date",
    )

    search_fields = (
        "content",
        "product__title",
        "user__username",
        "user__email",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "product",
        "user",
        "content",
        "status_badge",
        "replies_count",
        "like_count",
        "dislike_count",
        "jalali_created_date",
        "jalali_updated_date",
        "reply_button",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(self, request, obj=None):

        links = ()

        if request.user.has_perm(
            "products.questionreply"
        ):
            links += (
                "reply_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "product",
                        "user",
                        "status_badge",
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
                "متن",
                {
                    "fields": (
                        "content",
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
            ProductQuestionStatus.OPEN: "orange",
            ProductQuestionStatus.ANSWERED: "green",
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
    # Buttons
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
        "jalali_created_date",
    )

    search_fields = (
        "content",
        "question__content",
        "question__product__title",
        "sender__username",
        "sender__email",
    )

    list_filter = (
        "question__product",
        "created_date",
    )

    ordering = (
        "-created_date",
    )

    readonly_fields = (
        "sender",
        "jalali_created_date",
        "back_to_question_button",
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

            (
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
                    "متن",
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
                            "jalali_created_date",
                        )
                    },
                ),
                (
                    "لینک ها",
                    {
                        "fields": (
                            "back_to_question_button",
                        )
                    },
                ),
            )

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
                "متن",
                {
                    "fields": (
                        "content",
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

        question = request.GET.get(
            "question",
        )

        if question:

            initial["question"] = question

        return initial

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک سؤال",
    )
    def back_to_question_button(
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
