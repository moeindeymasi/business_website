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

from common.utils.logger import (
    log_auth,
)

from ...serializers import (
    CustomTokenRefreshSerializer,
)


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
