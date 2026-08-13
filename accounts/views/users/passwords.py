from dj_rest_auth.views import (
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetView,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from common.throttles import (
    CustomScopedRateThrottle,
)

from common.utils.logger import (
    log_auth,
)


# =========================================================
# Password Change
# =========================================================

class CustomPasswordChangeView(
    BaseResponseMixin,
    PasswordChangeView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "password_change"

    success_detail = (
        ".رمز عبور با موفقیت تغییر کرد"
    )

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        response = super().post(
            request,
            *args,
            **kwargs,
        )

        log_auth(
            event="PASSWORD_CHANGED",
            request=request,
            user=request.user,
        )

        return response


# =========================================================
# Password Reset
# =========================================================

class CustomPasswordResetView(
    BaseResponseMixin,
    PasswordResetView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "password_reset"

    success_detail = (
        ".درخواست بازیابی رمز عبور با موفقیت ثبت شد"
    )

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        response = super().post(
            request,
            *args,
            **kwargs,
        )

        log_auth(
            event="PASSWORD_RESET_REQUESTED",
            request=request,
            email=request.data.get(
                "email"
            ),
        )

        return response


# =========================================================
# Password Reset Confirm
# =========================================================

class CustomPasswordResetConfirmView(
    BaseResponseMixin,
    PasswordResetConfirmView,
):

    success_detail = (
        ".رمز عبور با موفقیت بازیابی شد"
    )

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        response = super().post(
            request,
            *args,
            **kwargs,
        )

        log_auth(
            event="PASSWORD_RESET_COMPLETED",
            request=request,
        )

        return response
