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


from ..models.posts import (
    Post,
)

from ..models.post_relations import (
    Comment,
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
