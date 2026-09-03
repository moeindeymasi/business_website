from dj_rest_auth.views import (
    LoginView,
    LogoutView,
)

from rest_framework_simplejwt.tokens import (
    RefreshToken,
    TokenError,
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
    log_cart,
    log_products,
)

from cart.services.cart import (
    CartService,
)

from cart.services.guest import (
    GuestCartService,
)

from products.services.viewed_product import (
    ViewedProductService,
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
                username=request.data.get(
                    "username"
                ),
            )

            # ==========================================
            # Merge Guest Cart
            # ==========================================

            session_key = (
                GuestCartService.get_session_key(
                    request
                )
            )

            if session_key:

                CartService.merge_guest_cart_with_strategy(
                    user=request.user,
                    session_key=session_key,
                    logger=log_cart,
                    log_context={
                        "request": request,
                        "user": request.user,
                    }
                )

                ViewedProductService.merge_session_to_user(
                    user=request.user,
                    session_key=session_key,
                    logger=log_products,
                    log_context={
                        "request": request,
                        "user": request.user,
                    }
                )

            return response

        except Exception as e:

            log_auth(
                event="LOGIN_FAILED",
                request=request,
                level="warning",
                exception=e,
                username=request.data.get(
                    "username"
                ),
            )

            log_login_failed(
                request=request,
                exception=e,
                username=request.data.get(
                    "username"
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
