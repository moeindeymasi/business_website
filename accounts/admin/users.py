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

from .inlines import (
    PersonalDiscountCodeInline,
)

from cart.models import (
    Cart,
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
        "username",
        "phonenumber",
        "email",
        "display_is_active",
        "is_staff",
        "jalali_created_date",
    )

    search_fields = (
        "username",
        "phonenumber",
        "email",
    )

    list_filter = (
        "is_staff",
        "is_active",
    )

    ordering = (
        "-created_date",
    )

    inlines = (
        PersonalDiscountCodeInline,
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

            links = (
                "go_to_profile_button",
            )

            if not (
                    request.user.is_superuser
                    or request.user.is_staff
            ):
                links += (
                    "go_to_cart_button",
                )

            if request.user.has_perm(
                "accounts:change_user",
            ):
                links += (
                    "activate_deactivate_user_button",
                )

            if request.user.has_perm(
                "discounts:add_personaldiscountcode",
            ) and not (obj.is_superuser or obj.is_staff):
                links += (
                    "create_discount_code_button",
                )

            fields = [
                (
                    "ثبت نام",
                    {
                        "fields": (
                            "username",
                            "phonenumber",
                            "email",
                            "referral_code",
                        )
                    },
                ),
                (
                    "اجازه ها",
                    {
                        "fields": (
                            "display_is_active",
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
                "اطلاعات",
                {
                    "fields": (
                        "username",
                        "phonenumber",
                        "email",
                        "password1",
                        "password2",
                    )
                },
            ),
            (
                "اجازه ها",
                {
                    "fields": (
                        "display_is_active",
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

            if (
                (request.user.is_superuser or request.user.is_staff)
                and
                request.user == obj
            ):
                return (
                    "jalali_created_date",
                    "jalali_updated_date",
                    "last_login",
                    "referral_code",
                    "go_to_profile_button",
                    "go_to_cart_button",
                    "activate_deactivate_user_button",
                    "create_discount_code_button",
                    "display_is_active",
                )

            return (
                "username",
                "email",
                "phonenumber",
                "jalali_created_date",
                "jalali_updated_date",
                "last_login",
                "referral_code",
                "go_to_profile_button",
                "go_to_cart_button",
                "activate_deactivate_user_button",
                "create_discount_code_button",
                "display_is_active",
            )

        return (
            "jalali_created_date",
            "jalali_updated_date",
            "last_login",
            "go_to_profile_button",
            "go_to_cart_button",
            "activate_deactivate_user_button",
            "create_discount_code_button",
            "display_is_active",
        )

    # =====================================================
    # Displays
    # =====================================================

    @admin.display(
        description="وضعیت",
    )
    def display_is_active(
        self,
        obj,
    ):

        if obj.is_active:

            return format_html(
                '<span style="color: green; font-weight: bold;">فعال</span>'
            )

        return format_html(
            '<span style="color: red; font-weight: bold;">غیر فعال</span>'
        )

    # =====================================================
    # Create Discount Code
    # =====================================================

    def create_discount_code(
        self,
        request,
        pk,
    ):

        user = get_object_or_404(
            User,
            pk=pk,
        )

        if user.is_superuser or user.is_staff:

            log_admin(
                event="PERSONAL_DISCOUNT_CREATE_DENIED",
                level="warning",
                request=request,
                user=request.user,
                object_id=user.pk,
                object_repr=str(user),
            )

            messages.error(
                request,
                "برای مدیران و کارکنان نمی‌توان کد تخفیف شخصی ایجاد کرد.",
            )

            return HttpResponseRedirect(
                reverse(
                    "admin:accounts_user_change",
                    args=[user.pk],
                )
            )

        return HttpResponseRedirect(
            reverse(
                "admin:discounts_personaldiscountcode_add",
            ) + f"?user={user.pk}"
        )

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
            path(
                "<int:pk>/create-discount/",
                self.admin_site.admin_view(
                    self.create_discount_code
                ),
                name="accounts_user_create_discount",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="لینک ایجاد کردن کد تخفیف",
    )
    def create_discount_code_button(
        self,
        obj,
    ):

        if not obj or not obj.pk:
            return "-"

        url = reverse(
            "admin:accounts_user_create_discount",
            args=[obj.pk],
        )

        return format_html(
            '<a class="button" href="{}">'
            "اضافه کردن کد تخفیف"
            "</a>",
            url,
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

    @admin.display(
        description="لینک سبد خرید",
    )
    def go_to_cart_button(
        self,
        obj,
    ):

        if not obj.pk:
            return "-"

        cart = getattr(
            obj,
            "cart",
            None,
        )

        if not cart:

            return (
                "سبد خرید ندارد"
            )

        url = reverse(
            "admin:cart_cart_change",
            args=[
                cart.pk,
            ],
        )

        return format_html(

            '<a class="button" href="{}">'
            "→ رفتن به سبد خرید"
            "</a>",

            url,
        )

    @admin.display(
        description="مدیریت حساب",
    )
    def activate_deactivate_user_button(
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
                '<span style="background-color:green;font-weight:bold;'
                'color: white; padding : 3px; border-radius: 3px;">'
                'فعال'
                '</span> | '
                '<a class="button" style="background-color:red;"'
                'href="{}">'
                "غیر فعال کردن کاربر"
                "</a>",
                url,
            )

        url = reverse(
            "admin:accounts_user_activate",
            args=[obj.pk],
        )

        return format_html(
            '<span style="background-color:red;font-weight:bold;'
            'color: white; padding : 3px; border-radius: 3px;">'
            'غیر فعال'
            '</span> | '
            '<a class="button" style="background-color:green;"'
            'href="{}">'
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

        super().save_model(
            request,
            obj,
            form,
            change,
        )

        obj.verify_phonenumber()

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

        perms_needed.discard(
            Cart._meta.verbose_name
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
        return (
            request.user.is_superuser
            or (
                request.user.is_staff
                and request.user.has_perm(
                    "accounts.view_user"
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
                    "accounts.view_user"
                )
            )
        )
