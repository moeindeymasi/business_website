from ..models import (
    Cart,
)


# =========================================================
# Guest Cart Service
# =========================================================

class GuestCartService:

    # =====================================================
    # Get Session Key
    # =====================================================

    @staticmethod
    def get_session_key(
        request,
    ):

        if not request.session.session_key:

            request.session.create()

        return (
            request.session.session_key
        )

    # =====================================================
    # Get Or Create Guest Cart
    # =====================================================

    @classmethod
    def get_cart(
        cls,
        request,
    ):

        session_key = (
            cls.get_session_key(
                request
            )
        )

        cart, created = (
            Cart.objects.get_or_create(
                session_key=session_key,
                defaults={
                    "user": None,
                }
            )
        )

        return cart
