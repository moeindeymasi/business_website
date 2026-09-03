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

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from common.utils.logger import (
    log_admin,
)

from ..models.post_relations import (
    Comment,
    CommentStatus,
)


# =========================================================
# Comment Admin
# =========================================================

@admin.register(Comment)
class CommentAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "COMMENT"

    list_display = (
        "id",
        "author",
        "post",
        "status_badge",
        "jalali_created_date",
    )

    search_fields = (
        "content",
        "author__username",
        "author__email",
        "post__title",
    )

    list_filter = (
        "status",
        "post",
    )

    ordering = (
        "-created_date",
    )

    actions = (
        "mark_as_approved",
        "mark_as_rejected",
    )

    readonly_fields = (
        "author",
        "post",
        "content",
        "status_badge",
        "jalali_created_date",
        "approve_reject_comment_button",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(self, request, obj=None):

        links = ()

        if request.user.has_perm(
            "blog:change_comment"
        ):
            links += (
                "approve_reject_comment_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "author",
                        "post",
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
                "تاریخ ها",
                {
                    "fields": (
                        "jalali_created_date",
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
            CommentStatus.PENDING: "orange",
            CommentStatus.REJECTED: "red",
            CommentStatus.APPROVED: "green",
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

        for comment in queryset:

            old = comment.status

            comment.approve()

            log_admin(
                event="COMMENT_APPROVED",
                request=request,
                user=request.user,
                object_id=comment.pk,
                object_repr=str(comment),
                changes={
                    "status": {
                        "old": old,
                        "new": comment.status,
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

        for comment in queryset:

            old = comment.status

            comment.reject()

            log_admin(
                event="COMMENT_REJECTED",
                request=request,
                user=request.user,
                object_id=comment.pk,
                object_repr=str(comment),
                changes={
                    "status": {
                        "old": old,
                        "new": comment.status,
                    }
                },
            )

    # =====================================================
    # Approve Comment
    # =====================================================

    def approve_comment(
        self,
        request,
        comment_id,
    ):

        comment = get_object_or_404(
            Comment,
            pk=comment_id,
        )

        comment.approve()

        log_admin(
            event="COMMENT_APPROVED",
            request=request,
            user=request.user,
            object_id=comment.pk,
            object_repr=str(comment),
        )

        messages.success(
            request,
            "کامنت تایید شد.",
        )

        return redirect(
            "admin:blog_comment_changelist",
        )

    # =====================================================
    # Reject Comment
    # =====================================================

    def reject_comment(
        self,
        request,
        comment_id,
    ):

        comment = get_object_or_404(
            Comment,
            pk=comment_id,
        )

        comment.reject()

        log_admin(
            event="COMMENT_REJECTED",
            request=request,
            user=request.user,
            object_id=comment.pk,
            object_repr=str(comment),
        )

        messages.success(
            request,
            "کامنت رد شد.",
        )

        return redirect(
            "admin:blog_comment_changelist",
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
                "<int:comment_id>/approve/",
                self.admin_site.admin_view(
                    self.approve_comment
                ),
                name="blog_comment_approve",
            ),
            path(
                "<int:comment_id>/reject/",
                self.admin_site.admin_view(
                    self.reject_comment
                ),
                name="blog_comment_reject",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت کامنت",
    )
    def approve_reject_comment_button(
        self,
        obj,
    ):

        approve_url = reverse(
            "admin:blog_comment_approve",
            args=[obj.pk],
        )

        reject_url = reverse(
            "admin:blog_comment_reject",
            args=[obj.pk],
        )

        if obj.status == CommentStatus.APPROVED:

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

        if obj.status == CommentStatus.REJECTED:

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
    # Redirect
    # =====================================================

    def response_change(
        self,
        request,
        obj,
    ):

        return HttpResponseRedirect(
            reverse(
                "admin:blog_comment_changelist"
            )
            + f"?post__id__exact={obj.post.pk}"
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
                    "blog.change_comment"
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
                    "blog.view_comment"
                )
            )
        )

    def has_module_permission(
        self,
        request,
    ):

        return False
