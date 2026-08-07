from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from .models import Profile
from . import serializers
from common.throttles import CustomScopedRateThrottle
from common.utils.logger import log_auth
from dj_rest_auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetView,
)
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)
from dj_rest_auth.registration.views import (
    RegisterView,
    ResendEmailVerificationView,
    VerifyEmailView,
)
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from common.mixins import BaseResponseMixin
from common.utils.auth_logger import (
    log_login_failed,
    log_invalid_token,
)
from .serializers import CustomTokenRefreshSerializer


class CustomRegisterView(BaseResponseMixin, RegisterView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "register"

    success_detail = ".ثبت‌نام با موفقیت انجام شد"

    def post(self, request, *args, **kwargs):

        response = super().post(
            request,
            *args,
            **kwargs
        )

        log_auth(
            event="REGISTER_SUCCESS",
            request=request,
            email=request.data.get("email"),
        )

        return response


class CustomLoginView(BaseResponseMixin, LoginView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "login"

    success_detail = ".ورود با موفقیت انجام شد"

    def post(self, request, *args, **kwargs):

        try:

            response = super().post(
                request,
                *args,
                **kwargs
            )

            log_auth(
                event="LOGIN_SUCCESS",
                request=request,
                user=request.user,
                email=request.data.get("email"),
            )

            return response

        except Exception as e:
            log_auth(
                event="LOGIN_FAILED",
                request=request,
                level="warning",
                exception=e,
                email=request.data.get("email"),
            )

            log_login_failed(
                request=request,
                exception=e,
                email=request.data.get("email"),
            )

            raise


class CustomLogoutView(BaseResponseMixin, LogoutView):

    success_detail = ".خروج با موفقیت انجام شد"

    def post(self, request, *args, **kwargs):

        refresh_token = request.data.get("refresh")

        if not refresh_token:

            log_auth(
                event="LOGOUT_NO_REFRESH_TOKEN",
                request=request,
                user=request.user,
                level="warning",
            )

        else:

            try:
                token = RefreshToken(refresh_token)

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


class CustomPasswordChangeView(BaseResponseMixin, PasswordChangeView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "password_change"

    success_detail = ".رمز عبور با موفقیت تغییر کرد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_CHANGED",
            request=request,
            user=request.user,
        )

        return response


class CustomPasswordResetView(BaseResponseMixin, PasswordResetView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "password_reset"

    success_detail = ".درخواست بازیابی رمز عبور با موفقیت ثبت شد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_RESET_REQUESTED",
            request=request,
            email=request.data.get("email"),
        )

        return response


class CustomPasswordResetConfirmView(BaseResponseMixin, PasswordResetConfirmView):

    success_detail = ".رمز عبور با موفقیت بازیابی شد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_RESET_COMPLETED",
            request=request,
        )

        return response


class CustomTokenRefreshView(BaseResponseMixin, TokenRefreshView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "token_refresh"

    success_detail = ".توکن با موفقیت تازه سازی شد"

    serializer_class = CustomTokenRefreshSerializer

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="TOKEN_REFRESH",
            request=request,
        )

        return response


class CustomTokenVerifyView(BaseResponseMixin, TokenVerifyView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "token_verify"

    success_detail = ".توکن با موفقیت تأیید شد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="TOKEN_VERIFIED",
            request=request,
        )

        return response


class CustomVerifyEmailView(BaseResponseMixin, VerifyEmailView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "verify_email"

    success_detail = ".ایمیل با موفقیت تأیید شد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="EMAIL_VERIFIED",
            request=request,
        )

        return response


class CustomResendEmailVerificationView(BaseResponseMixin, ResendEmailVerificationView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "resend_verify_email"

    success_detail = ".ایمیل تأیید با موفقیت مجدداً ارسال شد"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="VERIFICATION_EMAIL_SENT",
            request=request,
            email=request.data.get("email"),
        )

        return response


class ProfileRetrieveUpdateAPIView(BaseResponseMixin, RetrieveUpdateAPIView):

    throttle_classes = [CustomScopedRateThrottle]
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
            return serializers.ProfileDetailSerializer

        return serializers.ProfileUpdateSerializer

    def update(self, request, *args, **kwargs):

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
