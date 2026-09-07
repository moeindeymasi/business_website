from django import (
    forms,
)

from django.contrib import (
    admin,
    messages,
)

from django.shortcuts import (
    redirect,
    render,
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

from ..enums import (
    AvailabilityRequestStatus,
)

from ..models import (
    AvailabilityRequest,
)

from ..services.availability import (
    AvailabilityService,
)

from ..services.state_machines import (
    AvailabilityRequestStateMachine,
)


class ApproveAvailabilityForm(
    forms.Form,
):

    approved_quantity = forms.IntegerField(
        label="مقدار موجودشده",
        min_value=1,
        help_text="در صورت خالی بودن، مقدار درخواستی ثبت می‌شود.",
        required=False,
    )

    admin_note = forms.CharField(
        label="یادداشت ادمین",
        required=False,
        widget=forms.Textarea(
            attrs={
                "rows": 4,
                "placeholder": "یادداشت مربوط به تایید درخواست را وارد کنید...",
            }
        ),
    )


# =========================================================
# AvailabilityRequest Admin
# =========================================================

@admin.register(AvailabilityRequest)
class AvailabilityRequestAdmin(
    JalaliDateAdminMixin,
    AuditAdmin,
):

    object_name = "AVAILABILITY_REQUEST"

    list_display = (
        "id",
        "user",
        "variant",
        "quantity",
        "approved_quantity",
        "status_badge",
        "jalali_created_date",
    )

    list_filter = (
        "status",
        "created_date",
    )

    search_fields = (
        "id",
        "user__username",
        "variant__name",
    )

    ordering = (
        "-created_date",
    )

    actions = (
        "action_approve_direct",
        "action_reject_direct",
    )

    readonly_fields = (
        "user",
        "variant",
        "status_badge",
        "quantity",
        "approved_quantity",
        "pre_invoice",
        "admin_note",

        "approve_reject_request_button",

        "jalali_created_date",
        "jalali_updated_date",
    )

    # =====================================================
    # Fields
    # =====================================================

    def get_fieldsets(
        self,
        request,
        obj=None,
    ):

        links = ()

        if request.user.has_perm(
            "orders.change_availabilityrequest"
        ):
            links += (
                "approve_reject_request_button",
            )

        fields = [
            (
                "اطلاعات",
                {
                    "fields": (
                        "user",
                        "variant",
                        "status_badge",
                        "quantity",
                        "approved_quantity",
                        "pre_invoice",
                    )
                },
            ),
            (
                "یادداشت ادمین",
                {
                    "fields": (
                        "admin_note",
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
            AvailabilityRequestStatus.PENDING: "orange",
            AvailabilityRequestStatus.APPROVED: "teal",
            AvailabilityRequestStatus.REJECTED: "red",
            AvailabilityRequestStatus.COMPLETED: "green",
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
    # Approve Request
    # =====================================================

    def approve_request_view(
        self,
        request,
        object_id,
    ):

        avail_request = self.get_object(
            request,
            object_id,
        )

        if not avail_request:

            self.message_user(
                request,
                "درخواست یافت نشد.",
                level=messages.ERROR,
            )

            return redirect(
                "admin:orders_availabilityrequest_changelist",
            )

        if not AvailabilityRequestStateMachine.can_transition(
            avail_request.status,
            AvailabilityRequestStatus.APPROVED,
        ):

            self.message_user(
                request,
                "درخواست در وضعیت قابل تایید نیست.",
                level=messages.ERROR,
            )

            return redirect(
                "admin:orders_availabilityrequest_change",
                object_id,
            )

        if request.method == "POST":

            form = ApproveAvailabilityForm(
                request.POST,
            )

            if form.is_valid():

                approved_qty = (
                    form.cleaned_data.get(
                        "approved_quantity",
                    )
                    or avail_request.quantity
                )

                admin_note = form.cleaned_data.get(
                    "admin_note",
                )

                old_status = avail_request.status
                old_approved_quantity = avail_request.approved_quantity

                AvailabilityService.approve_request(
                    request_id=avail_request.id,
                    approved_quantity=approved_qty,
                    admin_note=admin_note,
                )

                log_admin(
                    event="AVAILABILITY_REQUEST_APPROVED",
                    request=request,
                    user=request.user,
                    object_id=avail_request.pk,
                    object_repr=str(avail_request),
                    changes={
                        "status": {
                            "old": old_status,
                            "new": AvailabilityRequestStatus.APPROVED,
                        },
                        "approved_quantity": {
                            "old": old_approved_quantity,
                            "new": approved_qty,
                        },
                    },
                )

                self.message_user(
                    request,
                    f"درخواست #{avail_request.id} تایید شد.",
                    level=messages.SUCCESS,
                )

                return redirect(
                    "admin:orders_availabilityrequest_change",
                    object_id,
                )

        else:

            form = ApproveAvailabilityForm(
                initial={
                    "approved_quantity": avail_request.quantity,
                },
            )

        context = {
            "title": f"تایید درخواست موجودی #{avail_request.id}",
            "form": form,
            "opts": self.model._meta,
            "object": avail_request,
        }

        return render(
            request,
            "admin/availability_approve.html",
            context,
        )

    # =====================================================
    # Reject Request
    # =====================================================

    def reject_request_view(
        self,
        request,
        object_id,
    ):

        avail_request = self.get_object(
            request,
            object_id,
        )

        if not avail_request:

            self.message_user(
                request,
                "درخواست یافت نشد.",
                level=messages.ERROR,
            )

            return redirect(
                "admin:orders_availabilityrequest_changelist",
            )

        if not AvailabilityRequestStateMachine.can_transition(
            avail_request.status,
            AvailabilityRequestStatus.REJECTED,
        ):

            self.message_user(
                request,
                "درخواست در وضعیت قابل رد شدن نیست.",
                level=messages.ERROR,
            )

            return redirect(
                "admin:orders_availabilityrequest_change",
                object_id,
            )

        old_status = avail_request.status

        AvailabilityService.reject_request(
            request_id=avail_request.id,
        )

        log_admin(
            event="AVAILABILITY_REQUEST_REJECTED",
            request=request,
            user=request.user,
            object_id=avail_request.pk,
            object_repr=str(avail_request),
            changes={
                "status": {
                    "old": old_status,
                    "new": AvailabilityRequestStatus.REJECTED,
                },
            },
        )

        self.message_user(
            request,
            f"درخواست #{avail_request.id} رد شد.",
            level=messages.SUCCESS,
        )

        return redirect(
            "admin:orders_availabilityrequest_change",
            object_id,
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
                "<path:object_id>/approve/",
                self.admin_site.admin_view(
                    self.approve_request_view,
                ),
                name="orders_availability_approve",
            ),
            path(
                "<path:object_id>/reject/",
                self.admin_site.admin_view(
                    self.reject_request_view,
                ),
                name="orders_availability_reject",
            ),
        ]

        return custom_urls + urls

    # =====================================================
    # Buttons
    # =====================================================

    @admin.display(
        description="مدیریت درخواست",
    )
    def approve_reject_request_button(
        self,
        obj,
    ):

        labels = {
            AvailabilityRequestStatus.APPROVED: ("تایید درخواست", "#20c923"),
            AvailabilityRequestStatus.REJECTED: ("رد درخواست", "#dc3545"),
        }

        approve_url = reverse(
            "admin:orders_availability_approve",
            args=[obj.pk],
        )

        reject_url = reverse(
            "admin:orders_availability_reject",
            args=[obj.pk],
        )

        button = ""

        buttons = []

        if AvailabilityRequestStateMachine.can_transition(
            obj.status,
            AvailabilityRequestStatus.APPROVED,
        ):

            label, bg_color = labels[AvailabilityRequestStatus.APPROVED]

            if obj.status != AvailabilityRequestStatus.PENDING:
                button = ('<span style="background-color:red;font-weight:bold;'
                          'color: white; padding : 3px; border-radius: 3px;">'
                          'رد شده'
                          '</span> | ')

            buttons.append(
                f'{button}'
                f'<a class="button" style="background-color: {bg_color}; '
                f'color: white; margin-right: 5px;" href="{approve_url}">{label}</a>'
            )

        if AvailabilityRequestStateMachine.can_transition(
            obj.status,
            AvailabilityRequestStatus.REJECTED,
        ):
            if obj.status != AvailabilityRequestStatus.PENDING:
                button = ('<span style="background-color:green;font-weight:bold;'
                          'color: white; padding : 3px; border-radius: 3px;">'
                          'تایید شده'
                          '</span> | ')

            label, bg_color = labels[AvailabilityRequestStatus.REJECTED]

            buttons.append(
                f'{button}'
                f'<a class="button" style="background-color: {bg_color}; '
                f'color: white; margin-right: 5px;" href="{reject_url}">{label}</a>'
            )

        return (
            format_html(
                "".join(buttons),
            )
            if buttons
            else "-"
        )

    # =====================================================
    # Actions
    # =====================================================

    @admin.action(
        description="تایید مستقیم درخواست‌های انتخاب‌شده",
    )
    def action_approve_direct(
        self,
        request,
        queryset,
    ):

        success_count = 0

        for req in queryset:

            if AvailabilityRequestStateMachine.can_transition(
                req.status,
                AvailabilityRequestStatus.APPROVED,
            ):

                old_status = req.status
                old_approved_quantity = req.approved_quantity

                AvailabilityService.approve_request(
                    request_id=req.id,
                    approved_quantity=req.quantity,
                )

                log_admin(
                    event="AVAILABILITY_REQUEST_APPROVED",
                    request=request,
                    user=request.user,
                    object_id=req.pk,
                    object_repr=str(req),
                    changes={
                        "status": {
                            "old": old_status,
                            "new": AvailabilityRequestStatus.APPROVED,
                        },
                        "approved_quantity": {
                            "old": old_approved_quantity,
                            "new": req.quantity,
                        },
                    },
                )

                success_count += 1

        self.message_user(
            request,
            f"{success_count} درخواست موجودی تایید شدند.",
            level=messages.SUCCESS,
        )

    @admin.action(
        description="رد درخواست‌های انتخاب‌شده",
    )
    def action_reject_direct(
        self,
        request,
        queryset,
    ):

        success_count = 0

        for req in queryset:

            if AvailabilityRequestStateMachine.can_transition(
                req.status,
                AvailabilityRequestStatus.REJECTED,
            ):

                old_status = req.status

                AvailabilityService.reject_request(
                    request_id=req.id,
                )

                log_admin(
                    event="AVAILABILITY_REQUEST_REJECTED",
                    request=request,
                    user=request.user,
                    object_id=req.pk,
                    object_repr=str(req),
                    changes={
                        "status": {
                            "old": old_status,
                            "new": AvailabilityRequestStatus.REJECTED,
                        },
                    },
                )

                success_count += 1

        self.message_user(
            request,
            f"{success_count} درخواست موجودی رد شدند.",
            level=messages.SUCCESS,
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
                    "orders.change_availabilityrequest",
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
                    "orders.view_availabilityrequest",
                )
            )
        )
