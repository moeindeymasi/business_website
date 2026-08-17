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
        "image_preview",
        "is_published",
        "comment_count",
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
        "comment_list_button",
        "jalali_created_date",
        "jalali_updated_date",
        "published_date",
        "image_preview",
        "large_image_preview",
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
                            "author",
                            "slug",
                            "views",
                            "is_published",
                            "large_image_preview",
                            "image",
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
                            "comment_list_button",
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
                        "is_published",
                        "image",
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
    # Buttons
    # =====================================================

    @admin.display(
        description="کامنت‌های پست",
    )
    def comment_list_button(
        self,
        obj,
    ):

        url = (
            reverse(
                "admin:blog_comment_changelist"
            )
            + f"?post__id={obj.pk}"
        )

        return format_html(
            '<a class="button" href="{}">'
            "مشاهده و مدیریت کامنت‌های این پست"
            "</a>",
            url,
        )

    # =====================================================
    # Image Preview
    # =====================================================

    @admin.display(
        description="عکس",
    )
    def image_preview(
        self,
        obj,
    ):

        image = obj.image

        if not image:

            return "-"

        return format_html(
            '<img src="{}" width="80" '
            'style="border-radius:6px;">',
            image.url,
        )

    @admin.display(
        description="پیش نمایش",
    )
    def large_image_preview(
        self,
        obj,
    ):

        image = obj.image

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
            image.url,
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
