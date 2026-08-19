from django import forms

from .models import SMSLog


# =========================================================
# SMS Form
# =========================================================

class SmsForm(
    forms.ModelForm,
):

    # =====================================================
    # User Filters
    # =====================================================

    send_to_all = forms.BooleanField(
        required=False,
        label="همه کاربران",
    )

    send_to_active = forms.BooleanField(
        required=False,
        label="کاربران فعال",
    )

    send_to_staff = forms.BooleanField(
        required=False,
        label="پشتیبانان",
    )

    send_to_superusers = forms.BooleanField(
        required=False,
        label="مدیران",
    )

    # =====================================================
    # Manual Recipients
    # =====================================================

    phone = forms.CharField(
        required=False,
        label="شماره موبایل",
        help_text=(
            "برای ارسال چندگانه، شماره‌ها را "
            "با کاما (,) جدا کنید."
        ),
    )

    username = forms.CharField(
        required=False,
        label="نام کاربری کاربران",
        help_text=(
            "برای ارسال چندگانه، نام‌های‌کاربری را "
            "با کاما (,) جدا کنید."
        ),
    )

    email = forms.CharField(
        required=False,
        label="ایمیل کاربران",
        help_text=(
            "برای ارسال چندگانه، ایمیل‌ها را "
            "با کاما (,) جدا کنید."
        ),
    )

    class Meta:

        model = SMSLog

        fields = [
            "message",
        ]

        widgets = {
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "cols": 40,
                },
            ),
        }
