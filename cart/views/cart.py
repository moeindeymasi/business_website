from rest_framework.generics import (
    RetrieveAPIView,
)


from rest_framework.permissions import (
    AllowAny,
)


from common.mixins.responses import (
    BaseResponseMixin,
)

from cart.services.cart import (
    CartService,
)

from cart.services.guest import (
    GuestCartService,
)


from .. import (
    serializers,
)


# =========================================================
# Cart Retrieve
# =========================================================


class CartRetrieveAPIView(
    BaseResponseMixin,
    RetrieveAPIView,
):

    serializer_class = (
        serializers.CartRetrieveSerializer
    )

    permission_classes = [
        AllowAny,
    ]

    success_detail = (
        ".سبد خرید با موفقیت دریافت شد"
    )

    def get_object(
        self,
    ):

        user = (
            self.request.user
            if self.request.user.is_authenticated
            else None
        )

        session_key = GuestCartService.get_session_key(
            request=self.request,
        )

        return CartService.get_cart(
            user=user,
            session_key=session_key,
        )
