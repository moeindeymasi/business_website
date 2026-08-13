from rest_framework.generics import (
    RetrieveUpdateAPIView,
)

from rest_framework.permissions import (
    IsAuthenticated,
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

from .. import (
    serializers
)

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
