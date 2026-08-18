from rest_framework.permissions import (
    BasePermission,
)


# =========================================================
# Cart Item Permission
# =========================================================


class IsCartItemOwner(
    BasePermission,
):

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):

        cart = obj.cart

        # User Cart

        if request.user.is_authenticated:

            return (
                cart.user
                ==
                request.user
            )

        # Guest Cart

        return (
            cart.session_key
            ==
            request.session.session_key
        )
