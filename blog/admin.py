from django.contrib import admin
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import path, reverse
from django.utils.html import format_html

from common.admin.audit import AuditAdmin
from common.mixins.admin import JalaliDateAdminMixin
from common.utils.logger import log_admin

from .models import (
    Comment,
    CommentStatus,
    Post,
    PostCategory,
)


# =========================================================
# Post Category Admin
# =========================================================

@admin.register(PostCategory)
class PostCategoryAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "POST_CATEGORY"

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
                    "blog.add_postcategory"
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
                    "blog.delete_postcategory"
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
                    "blog.change_postcategory"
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
                    "blog.view_postcategory"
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
                    "blog.view_postcategory"
                )
            )
        )


# =========================================================
# Post Admin
# =========================================================


@admin.register(Post)
class PostAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "POST"

    list_display = (
        "id",
        "author",
        "title",
        "is_published",
        "comment_count",
        "comment_actions",
        "jalali_created_date",
    )

    search_fields = (
        "title",
        "short_content",
        "content",
    )

    list_filter = (
        "is_published",
        "categories",
    )

    ordering = (
        "-created_date",
    )

    filter_horizontal = (
        "categories",
    )

    readonly_fields = (
        "author",
        "slug",
        "views",
        "comment_count",
        "jalali_created_date",
        "jalali_updated_date",
        "published_date",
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
                    "author",
                    "slug",
                    "views",
                    "is_published",
                )
            },
        ),
        (
            "عنوان و متن",
            {
                "fields": (
                    "title",
                    "short_content",
                    "content",
                )
            },
        ),
        (
            "کامنت ها",
            {
                "fields": (
                    "comment_count",
                    "comment_actions",
                )
            },
        ),
        (
            "تاریخ ها",
            {
                "fields": (
                    "jalali_created_date",
                    "jalali_updated_date",
                    "published_date",
                )
            },
        ),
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
                            "is_published",
                        )
                    },
                ),
                (
                    "عنوان و متن",
                    {
                        "fields": (
                            "title",
                            "short_content",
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

            obj.author = request.user

        super().save_model(
            request,
            obj,
            form,
            change,
        )

    # =====================================================
    # Comment Count
    # =====================================================

    @admin.display(
        description="تعداد کامنت",
        ordering="comments__count",
    )
    def comment_count(
        self,
        obj,
    ):

        return obj.comments.count()

    # =====================================================
    # Comment Actions
    # =====================================================

    @admin.display(
        description="کامنت‌های پست",
    )
    def comment_actions(
        self,
        obj,
    ):

        url = (
            reverse(
                "admin:blog_comment_changelist"
            )
            + f"?post__id__exact={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "مشاهده و مدیریت کامنت‌های این پست"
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
            Comment._meta.verbose_name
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
                    "blog.add_post"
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
                    "blog.delete_post"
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
                    "blog.change_post"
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
                    "blog.view_post"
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
                    "blog.view_post"
                )
            )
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
        "status",
        "jalali_created_date",
    )

    search_fields = (
        "content",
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
        "status",
        "jalali_created_date",
        "comment_actions",
    )

    fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "author",
                    "post",
                    "status",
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
        (
            "لینک‌ها",
            {
                "fields": (
                    "comment_actions",
                )
            },
        ),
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
    # Comment Actions
    # =====================================================

    @admin.display(
        description="مدیریت کامنت",
    )
    def comment_actions(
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
                '<span style="color:green;font-weight:bold;">'
                "تایید شده"
                "</span> | "
                '<a class="button" href="{}">'
                "رد کردن"
                "</a>",
                reject_url,
            )

        if obj.status == CommentStatus.REJECTED:

            return format_html(
                '<a class="button" href="{}">'
                "تایید کردن"
                "</a> | "
                '<span style="color:red;font-weight:bold;">'
                "رد شده"
                "</span>",
                approve_url,
            )

        return format_html(
            '<a class="button" href="{}">'
            "تایید"
            "</a> "
            '<a class="button" href="{}">'
            "رد"
            "</a>",
            approve_url,
            reject_url,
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
