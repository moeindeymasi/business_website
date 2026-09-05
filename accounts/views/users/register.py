from django.db import (
    transaction,
)

from django.conf import (
    settings,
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

from dj_rest_auth.registration.views import (
    RegisterView,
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

from accounts.services.otp import (
    PhoneOTPService,
)

from ...serializers import (
    CustomRegisterSerializer,
    SendPhoneOTPSerializer,
)


# =========================================================
# Register
# =========================================================

class CustomRegisterView(
    BaseResponseMixin,
    RegisterView,
):

    serializer_class = (
        CustomRegisterSerializer
    )

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "register"

    success_detail = (
        "ثبت‌نام با موفقیت انجام شد"
    )

    def post(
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

        # =====================================================
        # OTP
        # =====================================================

        if settings.PHONE_OTP_VERIFICATION:

            phone = serializer.validated_data[
                "phonenumber"
            ]

            otp_code = serializer.validated_data[
                "otp_code"
            ]

            valid, error = PhoneOTPService.verify(
                phone=phone,
                code=otp_code,
            )

            if not valid:

                return Response(
                    {
                        "success": False,
                        "detail": error,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # =====================================================
        # Create User
        # =====================================================

        with transaction.atomic():

            user = serializer.save(
                request
            )

            user.is_phone_verified = True

            user.save(
                update_fields=[
                    "is_phone_verified"
                ]
            )

        # =====================================================
        # Logging
        # =====================================================

        log_auth(
            event="REGISTER_SUCCESS",
            request=request,
            user=user,
            email=user.email,
            username=user.username,
        )

        return Response(
            {
                "success": True,
                "detail": self.success_detail,
            },
            status=status.HTTP_201_CREATED,
        )


# =========================================================
# Send Phone OTP
# =========================================================

class SendPhoneOTPView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        SendPhoneOTPSerializer
    )

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "send_otp"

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

        phone = serializer.validated_data[
            "phonenumber"
        ]

        result = PhoneOTPService.create_and_send(
            phone=phone,
        )

        if not result["success"]:

            return Response(
                {
                    "success": False,
                    "detail": result["error"],
                },
                status=(
                    status.HTTP_503_SERVICE_UNAVAILABLE
                ),
            )

        return Response(
            {
                "success": True,
                "detail": (
                    "کد تایید به شماره موبایل "
                    "شما ارسال شد."
                ),
                "expires_in": result[
                    "expires_in"
                ],
            },
            status=status.HTTP_200_OK,
        )
