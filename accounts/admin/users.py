from django.contrib import (
    admin,
)

from django.contrib.auth import (
    get_user_model,
)

from django.contrib.auth.admin import (
    UserAdmin,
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
    path,
    reverse,
)

from django.utils.html import (
    format_html,
)

from allauth.account.models import (
    EmailAddress,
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

from ..models.profiles import (
    Profile,
)

from communication.models import (
    Ticket,
)


User = get_user_model()


# =========================================================
# User Admin
# =========================================================

@admin.register(User)
class CustomUserAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
    UserAdmin,
):

    object_name = "USER"

    list_display = (
        "id",
        "email",
        "phonenumber",
        "is_superuser",
        "is_staff",
        "is_active",
        "jalali_created_date",
    )

    search_fields = (
        "email",
    )

    list_filter = (
        "is_staff",
        "is_active",
    )

    ordering = (
        "-created_date",
    )

    fieldsets = (
        (
            "ثبت نام",
            {
                "fields": (
                    "email",
                    "phonenumber",
                )
            },
        ),
        (
            "اجازه ها",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
        (
            "اجازه های گروهی",
            {
                "fields": (
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "تاریخ ها",
            {
                "fields": (
                    "jalali_created_date",
                    "jalali_updated_date",
                    "last_login",
                )
            },
        ),
        (
            "لینک ها",
            {
                "fields": (
                    "go_to_profile_button",
                    "user_actions",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            "اطلاعات",
            {
                "fields": (
                    "email",
                    "phonenumber",
                    "password1",
                    "password2",
                )
            },
        ),
        (
            "اجازه ها",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
        (
            "اجازه های گروهی",
            {
                "fields": (
                    "groups",
                    "user_permissions",
                )
            },
        ),
    )

    def get_readonly_fields(
        self,
        request,
        obj=None,
    ):

        if obj:

            return (
                "email",
                "phonenumber",
                "jalali_created_date",
                "jalali_updated_date",
                "last_login",
                "go_to_profile_button",
                "user_actions",
                "is_active",
            )

        return (
            "jalali_created_date",
            "jalali_updated_date",
            "last_login",
            "go_to_profile_button",
            "user_actions",
            "is_active",
        )

    @admin.display(
        description="لینک پروفایل",
    )
    def go_to_profile_button(
        self,
        obj,
    ):

        if not obj.pk:
            return "-"

        url = reverse(
            "admin:accounts_profile_change",
            args=[obj.profile.pk],
        )

        return format_html(
            '<a class="button" href="{}">'
            "→ رفتن به پروفایل"
            "</a>",
            url,
        )

    # =====================================================
    # Custom URLs
    # =====================================================

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/activate/",
                self.admin_site.admin_view(
                    self.activate_user
                ),
                name="accounts_user_activate",
            ),
            path(
                "<int:pk>/deactivate/",
                self.admin_site.admin_view(
                    self.deactivate_user
                ),
                name="accounts_user_deactivate",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Activate User
    # =====================================================

    def activate_user(
        self,
        request,
        pk,
    ):

        user = get_object_or_404(
            User,
            pk=pk,
        )

        old = user.is_active

        user.activate()

        log_admin(
            event="USER_ACTIVATED",
            request=request,
            user=request.user,
            object_id=user.pk,
            object_repr=str(user),
            changes={
                "is_active": {
                    "old": old,
                    "new": user.is_active,
                }
            },
        )

        messages.success(
            request,
            "کاربر با موفقیت فعال شد.",
        )

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[user.pk],
            )
        )

    # =====================================================
    # Deactivate User
    # =====================================================

    def deactivate_user(
        self,
        request,
        pk,
    ):

        user = get_object_or_404(
            User,
            pk=pk,
        )

        if user == request.user:

            log_admin(
                event="USER_DEACTIVATE_DENIED",
                level="warning",
                request=request,
                user=request.user,
                object_id=user.pk,
            )

            messages.error(
                request,
                "نمی‌توانید حساب خودتان را غیرفعال کنید.",
            )

        else:

            old = user.is_active

            user.deactivate()

            log_admin(
                event="USER_DEACTIVATED",
                request=request,
                user=request.user,
                object_id=user.pk,
                object_repr=str(user),
                changes={
                    "is_active": {
                        "old": old,
                        "new": user.is_active,
                    }
                },
            )

            messages.success(
                request,
                "کاربر با موفقیت غیرفعال شد.",
            )

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[user.pk],
            )
        )

    # =====================================================
    # User Actions
    # =====================================================

    @admin.display(
        description="مدیریت حساب",
    )
    def user_actions(
        self,
        obj,
    ):

        if obj is None:
            return "-"

        if obj.is_active:

            url = reverse(
                "admin:accounts_user_deactivate",
                args=[obj.pk],
            )

            return format_html(
                '<a class="button" href="{}">'
                "غیرفعال کردن کاربر"
                "</a>",
                url,
            )

        url = reverse(
            "admin:accounts_user_activate",
            args=[obj.pk],
        )

        return format_html(
            '<a class="button" href="{}">'
            "فعال کردن کاربر"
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

        user = super().save_model(
            request,
            obj,
            form,
            change,
        )

        user.verify_phonenumber()

        EmailAddress.objects.update_or_create(
            user=obj,
            defaults={
                "email": obj.email,
                "primary": True,
                "verified": True,
            },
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
            Profile._meta.verbose_name
        )

        perms_needed.discard(
            Ticket._meta.verbose_name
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
        return request.user.is_superuser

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
        return request.user.is_superuser

    def has_view_permission(
        self,
        request,
        obj=None,
    ):
        return request.user.is_superuser

    def has_module_permission(
        self,
        request,
    ):
        return request.user.is_superuser
