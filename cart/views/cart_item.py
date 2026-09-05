from rest_framework.generics import (
    CreateAPIView,
    UpdateAPIView,
    DestroyAPIView,
)


from rest_framework.permissions import (
    AllowAny,
)


from common.mixins.responses import (
    BaseResponseMixin,
)


from cart.models.cart_item import (
    CartItem,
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

from .. import (
    custom_permissions,
)

from common.utils.logger import (
    log_cart,
)


# =========================================================
# Cart Item Create
# =========================================================


class CartItemCreateAPIView(
    BaseResponseMixin,
    CreateAPIView,
):

    serializer_class = (
        serializers.CartItemCreateSerializer
    )

    permission_classes = [
        AllowAny,
    ]

    success_detail = (
        ".محصول با موفقیت به سبد خرید اضافه شد"
    )

    def perform_create(
        self,
        serializer,
    ):

        user = (
            self.request.user
            if self.request.user.is_authenticated
            else None
        )

        session_key = GuestCartService.get_session_key(
            self.request,
        )

        cart = CartService.get_cart(
            user=user,
            session_key=session_key,
        )

        item = CartService.add_item(
            cart=cart,
            variant=(
                serializer.validated_data[
                    "variant"
                ]
            ),
            quantity=(
                serializer.validated_data[
                    "quantity"
                ]
            ),
            logger=log_cart,
            log_context={
                "request": self.request,
                "user": self.request.user,
            },
        )

        serializer.instance = item


# =========================================================
# Cart Item Update
# =========================================================


class CartItemUpdateAPIView(
    BaseResponseMixin,
    UpdateAPIView,
):

    serializer_class = (
        serializers.CartItemUpdateSerializer
    )

    permission_classes = [
        custom_permissions.IsCartItemOwner,
    ]

    success_detail = (
        ".تعداد محصول با موفقیت بروزرسانی شد"
    )

    queryset = (
        CartItem.objects
        .select_related(
            "cart",
            "variant",
        )
    )

    lookup_field = (
        "pk"
    )

    def perform_update(
        self,
        serializer,
    ):

        item = self.get_object()

        CartService.update_quantity(
            item=item,
            quantity=(
                serializer.validated_data[
                    "quantity"
                ]
            ),
            logger=log_cart,
            log_context={
                "request": self.request,
                "user": self.request.user,
            },
        )


# =========================================================
# Cart Item Delete
# =========================================================

class CartItemDeleteAPIView(
    BaseResponseMixin,
    DestroyAPIView,
):

    permission_classes = [
        custom_permissions.IsCartItemOwner,
    ]

    success_detail = (
        ".محصول با موفقیت از سبد خرید حذف شد"
    )

    queryset = (
        CartItem.objects.all()
    )

    def perform_destroy(
        self,
        instance,
    ):

        CartService.remove_item(
            instance,
            logger=log_cart,
            log_context={
                "request": self.request,
                "user": self.request.user,
            },
        )
