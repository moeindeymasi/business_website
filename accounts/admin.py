from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Profile
from django.contrib.auth.admin import UserAdmin
from allauth.account.models import EmailAddress
from django.urls import reverse
from django.utils.html import format_html
from django.http import HttpResponseRedirect
from django.urls import path, reverse
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.http import HttpResponseRedirect
from common.admin.audit import AuditAdmin
from common.admin.mixins import JalaliDateAdminMixin
from common.utils.logger import log_admin

User = get_user_model()


@admin.register(User)
class CustomUserAdmin(JalaliDateAdminMixin, AuditAdmin, UserAdmin):
    object_name = "USER"
    list_display = (
        "id",
        'email',
        'phonenumber',
        'is_superuser',
        'is_staff',
        'is_active',
        'jalali_created_date',
    )
    search_fields = (
        'email',
    )
    list_filter = (
        'is_staff',
        'is_active',
    )
    ordering = (
        '-created_date',
    )

    readonly_fields = (
        'email',
        'phonenumber',
        'jalali_created_date',
        'jalali_updated_date',
        'last_login',
        'go_to_profile_button',
        "user_actions",
        'is_active',
    )

    fieldsets = (
        ('ثبت نام', {
            'fields': (
                'email',
                'phonenumber',
            )
        }),
        ('اجازه ها', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
            )
        }),
        ('اجازه های گروهی', {
            'fields': (
                'groups',
                'user_permissions',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
                'last_login',
            )
        }),
        ("لینک ها", {
            "fields": (
                "go_to_profile_button",
                "user_actions",
            )
        }),
    )

    add_fieldsets = (
        ('اطلاعات', {
            'fields': (
                'email',
                'phonenumber',
                'password1',
                'password2',
            )
        }),
        ('اجازه ها', {
            'fields': (
                'is_staff',
                'is_active',
                'is_superuser',
            )
        }),
        ('اجازه های گروهی', {
            'fields': (
                'groups',
                'user_permissions',
            )
        }),
    )

    @admin.display(description="لینک پروفایل")
    def go_to_profile_button(self, obj):
        if not obj.pk:
            return "-"

        url = reverse(
            "admin:accounts_profile_change",
            args=[obj.profile.pk],
        )

        return format_html(
            '<a class="button" href="{}">→ رفتن به پروفایل</a>',
            url,
        )

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:pk>/activate/",
                self.admin_site.admin_view(self.activate_user),
                name="accounts_user_activate",
            ),
            path(
                "<int:pk>/deactivate/",
                self.admin_site.admin_view(self.deactivate_user),
                name="accounts_user_deactivate",
            ),
        ]

        return custom_urls + urls

    def activate_user(self, request, pk):
        user = get_object_or_404(User, pk=pk)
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
            "کاربر با موفقیت فعال شد."
        )

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[user.pk],
            )
        )

    def deactivate_user(self, request, pk):
        user = get_object_or_404(User, pk=pk)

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
                "نمی‌توانید حساب خودتان را غیرفعال کنید."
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
                "کاربر با موفقیت غیرفعال شد."
            )

        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[user.pk],
            )
        )

    @admin.display(description="مدیریت حساب")
    def user_actions(self, obj):

        if obj == None:
            return "-"

        if obj.is_active:
            url = reverse(
                "admin:accounts_user_deactivate",
                args=[obj.pk],
            )

            return format_html(
                '<a class="button" href="{}">غیرفعال کردن کاربر</a>',
                url,
            )

        url = reverse(
            "admin:accounts_user_activate",
            args=[obj.pk],
        )

        return format_html(
            '<a class="button" href="{}">فعال کردن کاربر</a>',
            url,
        )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        EmailAddress.objects.update_or_create(
            user=obj,
            defaults={
                "email": obj.email,
                "primary": True,
                "verified": True,
            }
        )

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(Profile)
class ProfileAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "PROFILE"
    list_display = (
        "id",
        'user',
        'large_image_preview',
        'first_name',
        'last_name',
        'jalali_created_date',
    )
    search_fields = (
        'user__email',
        'first_name',
        'last_name',
    )
    list_filter = (
        'user__is_staff',
        'user__is_active',
    )
    ordering = (
        '-created_date',
    )

    readonly_fields = (
        'user',
        'first_name',
        'last_name',
        'image',
        'description',
        'jalali_created_date',
        'jalali_updated_date',
        'go_to_user_button',
        'large_image_preview',
    )

    fieldsets = (
        ('اطلاعات', {
            'fields': (
                'user',
                'first_name',
                'last_name',
                # 'image',
                'large_image_preview',
                'description',
            )
        }),
        ('تاریخ ها', {
            'fields': (
                'jalali_created_date',
                'jalali_updated_date',
            )
        }),
        ("لینک ها", {
            "fields": (
                "go_to_user_button",
            )
        }),
    )

    @admin.display(description="لینک کاربر")
    def go_to_user_button(self, obj):
        if obj is None:
            return "-"

        url = reverse(
            "admin:accounts_user_change",
            args=[obj.user.pk],
        )

        return format_html(
            '<a class="button" href="{}">→ رفتن به کاربر</a>',
            url,
        )

    @admin.display(description="عکس پروفایل")
    def large_image_preview(self, obj):
        image = obj.image

        if not image:
            return "-"

        return format_html(
            '''
            <a href="{0}" target="_blank">
                <img src="{0}" width="240"
                    style="border:1px solid #ddd;border-radius:8px;">
            </a>
            ''',
            image.url,
        )

    def response_change(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(
            reverse(
                "admin:accounts_user_change",
                args=[obj.user.pk]
            )
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return False
