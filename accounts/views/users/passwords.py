from django.contrib.auth import (
    get_user_model,

)

from dj_rest_auth.views import (
    PasswordChangeView,
)

from rest_framework import (
    status,
)

from rest_framework.generics import (
    CreateAPIView,
)

from rest_framework.response import (
    Response,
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

from ... import (
    serializers,
)

from accounts.services.otp import (
    PhoneOTPService,
)

from django.db import (
    transaction,
)

User = get_user_model()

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
# Password Reset - Send OTP
# =========================================================

class PasswordResetRequestView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        serializers.PasswordResetRequestSerializer
    )

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "password_reset"

    def create(
        self,
        request,
        *args,
        **kwargs,
    ):

        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        phone = (
            serializer.validated_data[
                "phonenumber"
            ]
        )

        result = (
            PhoneOTPService.create_and_send(
                phone=phone,
            )
        )

        if not result["success"]:

            return Response(
                {
                    "success": False,
                    "detail": result["error"],
                },
                status=(
                    status
                    .HTTP_503_SERVICE_UNAVAILABLE
                ),
            )

        log_auth(
            event="PASSWORD_RESET_OTP_SENT",
            request=request,
            user=User.objects.get(
                phonenumber=phone,
            ),
        )

        return Response(
            {
                "success": True,
                "detail": (
                    "کد تایید به شماره موبایل "
                    "شما ارسال شد."
                ),
                "expires_in": (
                    result["expires_in"]
                ),
            },
            status=status.HTTP_200_OK,
        )


# =========================================================
# Password Reset - Confirm
# =========================================================

class PasswordResetConfirmView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        serializers.PasswordResetConfirmSerializer
    )

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "password_reset_confirm"

    def create(
        self,
        request,
        *args,
        **kwargs,
    ):

        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        phone = (
            serializer.validated_data[
                "phonenumber"
            ]
        )

        otp_code = (
            serializer.validated_data[
                "otp_code"
            ]
        )

        new_password = (
            serializer.validated_data[
                "new_password1"
            ]
        )

        # =================================================
        # User
        # =================================================

        user = User.objects.get(
            phonenumber=phone,
        )

        # =================================================
        # Verify OTP
        # =================================================

        valid, error = (
            PhoneOTPService.verify(
                phone=phone,
                code=otp_code,
            )
        )

        if not valid:

            return Response(
                {
                    "success": False,
                    "detail": error,
                },
                status=(
                    status.HTTP_400_BAD_REQUEST
                ),
            )

        # =================================================
        # Change Password
        # =================================================

        with transaction.atomic():

            user.set_password(
                new_password
            )

            user.save(
                update_fields=[
                    "password",
                ]
            )

        # =================================================
        # Logging
        # =================================================

        log_auth(
            event="PASSWORD_RESET_COMPLETED",
            request=request,
            user=user,
        )

        return Response(
            {
                "success": True,
                "detail": (
                    ".رمز عبور با موفقیت تغییر کرد"
                ),
            },
            status=status.HTTP_200_OK,
        )
