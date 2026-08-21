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

        session_key = (
            request.session.session_key
        )

        if not session_key:

            return False

        return (
            cart.session_key
            ==
            session_key
        )
