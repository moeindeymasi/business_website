from django.contrib import (
    admin,
)

from django.contrib.auth import (
    get_user_model,
)

from django.contrib import (
    messages,
)

from django.db.models import (
    Q,
)

from common.admin.audit import (
    AuditAdmin,
)

from common.mixins.admin import (
    JalaliDateAdminMixin,
)

from .forms import (
    SmsForm,
)

from .models import (
    SMSLog,
    SMSLogItem,
)

from .tasks import (
    send_bulk_sms,
)


User = get_user_model()


# =========================================================
# SMS Log Item Inline
# =========================================================

class SMSLogItemInline(
    admin.TabularInline,
):

    model = SMSLogItem

    extra = 0

    readonly_fields = (
        "phone",
        "success",
        "provider_message_id",
        "error",
    )

    fields = readonly_fields

    # =====================================================
    # Permissions
    # =====================================================

    def has_add_permission(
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

    def has_change_permission(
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

        return request.user.is_superuser


# =========================================================
# SMS Log
# =========================================================

@admin.register(SMSLog)
class SMSLogAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "SMS_LOG"

    list_display = (
        "id",
        "sender",
        "recipients_count",
        "success_count",
        "failed_count",
        "jalali_created_date",
    )

    inlines = (
        SMSLogItemInline,
    )

    search_fields = (
        "message",
        "sender__username",
        "sender__email",
    )

    ordering = (
        "-created_date",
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
                    "اطلاعات",
                    {
                        "fields": (
                            "sender",
                            "recipients_count",
                            "success_count",
                            "failed_count",
                        )
                    },
                ),
                (
                    "متن",
                    {
                        "fields": (
                            "message",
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
            )

        return (
            (
                "متن",
                {
                    "fields": (
                        "message",
                    )
                },
            ),
            (
                "گزینه ها",
                {
                    "fields": (
                        "send_to_all",
                        "send_to_active",
                        "send_to_staff",
                        "send_to_superusers",
                    )
                },
            ),
            (
                "انتخاب مستقیم",
                {
                    "fields": (
                        "phone",
                        "username",
                        "email",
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
                "sender",
                "message",
                "recipients_count",
                "success_count",
                "failed_count",
                "jalali_created_date",
            )

        return ()

    # =====================================================
    # Form
    # =====================================================

    def get_form(
        self,
        request,
        obj=None,
        change=False,
        **kwargs,
    ):

        if not change:

            return SmsForm

        return super().get_form(
            request,
            obj,
            change,
            **kwargs,
        )

    # =====================================================
    # Save Model
    # =====================================================

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):

        if not change:

            data = form.cleaned_data

            phones_to_send = set()

            # ---------------------------------------------
            # Manual Phone Numbers
            # ---------------------------------------------

            if data.get("phone"):

                for phone in data["phone"].split(","):

                    phone_clean = (
                        phone.strip()
                    )

                    if phone_clean:

                        phones_to_send.add(
                            phone_clean
                        )

            # ---------------------------------------------
            # User Usernames
            # ---------------------------------------------

            if data.get("username"):

                for username in data["username"].split(","):

                    username = username.strip()

                    if not username:

                        continue

                    user = (
                        User.objects
                        .filter(
                            username=username,
                        )
                        .first()
                    )

                    if (
                        user
                        and hasattr(
                            user,
                            "phonenumber",
                        )
                        and user.phonenumber
                    ):

                        phones_to_send.add(
                            user.phonenumber
                        )

            # ---------------------------------------------
            # User Emails
            # ---------------------------------------------

            if data.get("email"):

                for email in data["email"].split(","):

                    email = email.strip()

                    if not email:

                        continue

                    user = (
                        User.objects
                        .filter(
                            email=email,
                        )
                        .first()
                    )

                    if (
                        user
                        and hasattr(
                            user,
                            "phonenumber",
                        )
                        and user.phonenumber
                    ):

                        phones_to_send.add(
                            user.phonenumber
                        )

            # ---------------------------------------------
            # User Filters
            # ---------------------------------------------

            user_filters = Q()

            if data.get("send_to_all"):

                user_filters = Q()

            else:

                if data.get(
                    "send_to_active"
                ):

                    user_filters |= Q(
                        is_active=True,
                    )

                if data.get(
                    "send_to_staff"
                ):

                    user_filters |= Q(
                        is_staff=True,
                    )

                if data.get(
                    "send_to_superusers"
                ):

                    user_filters |= Q(
                        is_superuser=True,
                    )

            if (
                data.get("send_to_all")
                or data.get("send_to_active")
                or data.get("send_to_staff")
                or data.get("send_to_superusers")
            ):

                users_list = (
                    User.objects
                    .filter(
                        user_filters,
                    )
                    .values_list(
                        "phonenumber",
                        flat=True,
                    )
                )

                for phone in users_list:

                    if phone:

                        phones_to_send.add(
                            str(phone)
                        )

            # ---------------------------------------------
            # Empty Recipients
            # ---------------------------------------------

            if not phones_to_send:

                messages.error(
                    request,
                    (
                        "خطا: هیچ شماره تلفنی برای "
                        "ارسال یافت نشد یا فیلترها خالی بودند."
                    ),
                )

                return

            # ---------------------------------------------
            # Main Log
            # ---------------------------------------------

            obj.sender = request.user

            obj.recipients_count = (
                len(phones_to_send)
            )

            super().save_model(
                request,
                obj,
                form,
                change,
            )

            # ---------------------------------------------
            # Log Items
            # ---------------------------------------------

            log_items = [
                SMSLogItem(
                    log=obj,
                    phone=phone,
                )
                for phone in phones_to_send
            ]

            SMSLogItem.objects.bulk_create(
                log_items
            )

            # ---------------------------------------------
            # Celery
            # ---------------------------------------------

            send_bulk_sms.delay(
                obj.id,
                correlation_id=(
                    request.correlation_id
                ),
            )

            messages.success(
                request,
                (
                    "کمپین پیامکی با موفقیت ایجاد شد. "
                    f"{len(phones_to_send)} پیامک "
                    "در صف ارسال قرار گرفتند."
                ),
            )

        else:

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
            SMSLogItem._meta.verbose_name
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

        return False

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


# =========================================================
# SMS Log Item
# =========================================================

@admin.register(SMSLogItem)
class SMSLogItemAdmin(
    AuditAdmin,
):

    object_name = "SMS_LOG_ITEM"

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

        return False

    def has_view_permission(
        self,
        request,
        obj=None,
    ):

        return False

    def has_module_permission(
        self,
        request,
    ):

        return False
