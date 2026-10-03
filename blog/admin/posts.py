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
)

from django.urls import (
    reverse,
    path,
)

from common.utils.logger import (
    log_admin,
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

from common.utils.date import (
    to_jalali,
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
        "display_is_published",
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
        "display_published_date",
        "image_preview",
        "large_image_preview",
        "display_is_published",
        "publish_unpublish_post_button",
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

            links = ()

            if request.user.has_perm(
                "blog.change_post"
            ):
                links += (
                    "publish_unpublish_post_button",
                )

            fields = [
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
                            "display_is_published",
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
                            "display_published_date",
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
                        "display_is_published",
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
    # Displays
    # =====================================================

    @admin.display(
        description="زمان انتشار",
    )
    def display_published_date(
        self,
        obj,
    ):

        if not obj or not obj.published_date:
            return "-"

        return to_jalali(
            obj.finalized_date,
            "%Y/%m/%d - %H:%M:%S",
        )

    @admin.display(
        description="وضعیت انتشار",
    )
    def display_is_published(
        self,
        obj,
    ):

        if obj.callback_received:

            return format_html(
                '<span style="color: green; font-weight: bold;">منتشر شده</span>'
            )

        return format_html(
            '<span style="color: orange; font-weight: bold;">منتشر نشده</span>'
        )

    # =====================================================
    # Publish Post
    # =====================================================

    def publish_post(
        self,
        request,
        pk,
    ):

        post = get_object_or_404(
            Post,
            pk=pk,
        )

        old = post.is_active

        post.publish()

        log_admin(
            event="POST_PUBLISHED",
            request=request,
            user=request.user,
            object_id=post.pk,
            object_repr=str(post),
            changes={
                "is_published": {
                    "old": old,
                    "new": post.is_published,
                }
            },
        )

        messages.success(
            request,
            "پست با موفقیت منتشر شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:blog_post_change",
                args=[post.pk],
            )
        )

    # =====================================================
    # Unpublish Post
    # =====================================================

    def unpublish_post(
        self,
        request,
        pk,
    ):

        post = get_object_or_404(
            Post,
            pk=pk,
        )

        old = post.is_active

        post.deactivate()

        log_admin(
            event="POST_UNPUBLISHED",
            request=request,
            user=request.user,
            object_id=post.pk,
            object_repr=str(post),
            changes={
                "is_published": {
                    "old": old,
                    "new": post.is_published,
                }
            },
        )

        messages.success(
            request,
            "پست با موفقیت از حالت انتشار خارج شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:blog_post_change",
                args=[post.pk],
            )
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/publish/",
                self.admin_site.admin_view(
                    self.publish_post
                ),
                name="blog_post_publish",
            ),
            path(
                "<int:pk>/unpublish/",
                self.admin_site.admin_view(
                    self.unpublish_post
                ),
                name="blog_post_unpublish",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت پست",
    )
    def publish_unpublish_post_button(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        if obj.is_published:

            url = reverse(
                "admin:blog_post_unpublish",
                args=[obj.pk],
            )

            return format_html(
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'منتشر شده'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "از حالت انتشار درآوردن پست"
                "</a>",
                url,
            )

        url = reverse(
            "admin:blog_post_publish",
            args=[obj.pk],
        )

        return format_html(
            '<span style="background-color:red;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'منتشر نشده'
            '</span> | '
            '<a class="button" style="background-color:green;"'
            'href="{}">'
            "منتشر کردن پست"
            "</a>",
            url,
        )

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
