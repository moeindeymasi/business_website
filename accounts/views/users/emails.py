from dj_rest_auth.registration.views import (
    ResendEmailVerificationView,
    VerifyEmailView,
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
# Verify Email
# =========================================================

class CustomVerifyEmailView(
    BaseResponseMixin,
    VerifyEmailView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "verify_email"

    success_detail = (
        ".ایمیل با موفقیت تأیید شد"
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
            event="EMAIL_VERIFIED",
            request=request,
        )

        return response


# =========================================================
# Resend Email Verification
# =========================================================

class CustomResendEmailVerificationView(
    BaseResponseMixin,
    ResendEmailVerificationView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "resend_verify_email"

    success_detail = (
        ".ایمیل تأیید با موفقیت مجدداً ارسال شد"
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
            event="VERIFICATION_EMAIL_SENT",
            request=request,
            email=request.data.get(
                "email"
            ),
        )

        return response
