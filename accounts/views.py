from django.db import transaction

from rest_framework import status
from rest_framework.generics import (
    CreateAPIView,
    RetrieveUpdateAPIView,
)
from rest_framework.permissions import (
    IsAuthenticated,
)
from rest_framework.response import Response

from dj_rest_auth.registration.views import (
    RegisterView,
    ResendEmailVerificationView,
    VerifyEmailView,
)

from dj_rest_auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetView,
)

from rest_framework_simplejwt.tokens import (
    RefreshToken,
    TokenError,
)

from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)

from common.mixins.responses import (
    BaseResponseMixin,
)

from common.throttles import (
    CustomScopedRateThrottle,
)

from common.utils.auth_logger import (
    log_invalid_token,
    log_login_failed,
)

from common.utils.logger import (
    log_auth,
)

from accounts.services.otp import (
    PhoneOTPService,
)

from . import serializers

from .models import Profile

from .serializers import (
    CustomRegisterSerializer,
    CustomTokenRefreshSerializer,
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

        phone = serializer.validated_data[
            "phonenumber"
        ]

        otp_code = serializer.validated_data[
            "otp_code"
        ]

        # =====================================================
        # OTP
        # =====================================================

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

        # =====================================================
        # Logging
        # =====================================================

        log_auth(
            event="REGISTER_SUCCESS",
            request=request,
            email=user.email,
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


# =========================================================
# Login
# =========================================================

class CustomLoginView(
    BaseResponseMixin,
    LoginView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "login"

    success_detail = (
        ".ورود با موفقیت انجام شد"
    )

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        try:

            response = super().post(
                request,
                *args,
                **kwargs,
            )

            log_auth(
                event="LOGIN_SUCCESS",
                request=request,
                user=request.user,
                email=request.data.get(
                    "email"
                ),
            )

            return response

        except Exception as e:

            log_auth(
                event="LOGIN_FAILED",
                request=request,
                level="warning",
                exception=e,
                email=request.data.get(
                    "email"
                ),
            )

            log_login_failed(
                request=request,
                exception=e,
                email=request.data.get(
                    "email"
                ),
            )

            raise


# =========================================================
# Logout
# =========================================================

class CustomLogoutView(
    BaseResponseMixin,
    LogoutView,
):

    success_detail = (
        ".خروج با موفقیت انجام شد"
    )

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):

        refresh_token = request.data.get(
            "refresh"
        )

        if not refresh_token:

            log_auth(
                event="LOGOUT_NO_REFRESH_TOKEN",
                request=request,
                user=request.user,
                level="warning",
            )

        else:

            try:

                token = RefreshToken(
                    refresh_token
                )

                token.blacklist()

                log_auth(
                    event="REFRESH_TOKEN_BLACKLISTED",
                    request=request,
                    user=request.user,
                )

            except TokenError as exc:

                # Token نامعتبر یا قبلاً blacklist شده

                log_auth(
                    event="REFRESH_TOKEN_INVALID",
                    request=request,
                    user=request.user,
                    level="warning",
                    exception=exc,
                )

                log_invalid_token(
                    request=request,
                    event="INVALID_REFRESH_TOKEN",
                    user=request.user,
                    exception=exc,
                )

            except Exception as exc:

                # خطای غیرمنتظره در blacklist

                log_auth(
                    event="REFRESH_TOKEN_BLACKLIST_FAILED",
                    request=request,
                    user=request.user,
                    level="error",
                    exception=exc,
                )

        response = super().post(
            request,
            *args,
            **kwargs,
        )

        log_auth(
            event="LOGOUT_SUCCESS",
            request=request,
            user=request.user,
        )

        return response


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


# =========================================================
# Token Refresh
# =========================================================

class CustomTokenRefreshView(
    BaseResponseMixin,
    TokenRefreshView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "token_refresh"

    success_detail = (
        ".توکن با موفقیت تازه سازی شد"
    )

    serializer_class = (
        CustomTokenRefreshSerializer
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
            event="TOKEN_REFRESH",
            request=request,
        )

        return response


# =========================================================
# Token Verify
# =========================================================

class CustomTokenVerifyView(
    BaseResponseMixin,
    TokenVerifyView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "token_verify"

    success_detail = (
        ".توکن با موفقیت تأیید شد"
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
            event="TOKEN_VERIFIED",
            request=request,
        )

        return response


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


# =========================================================
# Profile
# =========================================================

class ProfileRetrieveUpdateAPIView(
    BaseResponseMixin,
    RetrieveUpdateAPIView,
):

    throttle_classes = [
        CustomScopedRateThrottle,
    ]

    throttle_scope = "profile_update"

    success_details = {
        "GET": ".پروفایل با موفقیت دریافت شد",
        "PUT": ".پروفایل با موفقیت به‌روزرسانی شد",
        "PATCH": ".پروفایل با موفقیت به‌روزرسانی شد",
    }

    permission_classes = [
        IsAuthenticated,
    ]

    def get_object(self):

        return self.request.user.profile

    def get_serializer_class(self):

        if self.request.method == "GET":

            return (
                serializers.ProfileDetailSerializer
            )

        return (
            serializers.ProfileUpdateSerializer
        )

    def update(
        self,
        request,
        *args,
        **kwargs,
    ):

        response = super().update(
            request,
            *args,
            **kwargs,
        )

        log_auth(
            event="PROFILE_UPDATED",
            request=request,
            user=request.user,
        )

        return response
