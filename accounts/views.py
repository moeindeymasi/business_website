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


class CustomRegisterView(RegisterView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "register"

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


class CustomLoginView(LoginView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "login"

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

            raise


class CustomLogoutView(LogoutView):

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="LOGOUT",
            request=request,
            user=request.user,
        )

        return response


class CustomPasswordChangeView(PasswordChangeView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "password_change"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_CHANGED",
            request=request,
            user=request.user,
        )

        return response


class CustomPasswordResetView(PasswordResetView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_RESET_REQUESTED",
            request=request,
            email=request.data.get("email"),
        )

        return response


class CustomPasswordResetConfirmView(PasswordResetConfirmView):

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="PASSWORD_RESET_COMPLETED",
            request=request,
        )

        return response


class CustomTokenRefreshView(TokenRefreshView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "token_refresh"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="TOKEN_REFRESH",
            request=request,
        )

        return response


class CustomTokenVerifyView(TokenVerifyView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "token_verify"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="TOKEN_VERIFIED",
            request=request,
        )

        return response


class CustomVerifyEmailView(VerifyEmailView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "verify_email"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="EMAIL_VERIFIED",
            request=request,
        )

        return response


class CustomResendEmailVerificationView(ResendEmailVerificationView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "resend_verify_email"

    def post(self, request, *args, **kwargs):

        response = super().post(request, *args, **kwargs)

        log_auth(
            event="VERIFICATION_EMAIL_SENT",
            request=request,
            email=request.data.get("email"),
        )

        return response


class ProfileRetrieveUpdateAPIView(RetrieveUpdateAPIView):

    throttle_classes = [CustomScopedRateThrottle]
    throttle_scope = "profile_update"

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
