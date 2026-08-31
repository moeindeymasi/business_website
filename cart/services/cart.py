from django.db import (
    transaction,
)


from cart.models import (
    Cart,
    CartItem,
)

from django.conf import (
    settings,
)

from .. import (
    custom_exceptions,
)

# =========================================================
# Cart Service
# =========================================================


class CartService:

    # =====================================================
    # Get Cart
    # =====================================================

    @classmethod
    def get_cart(
        cls,
        user=None,
        session_key=None,
    ):

        if user:

            return cls.get_user_cart(
                user
            )

        if session_key:

            return cls.get_guest_cart(
                session_key
            )

        raise custom_exceptions.CartIdentityException()

    # =========================================================
    # Get User Cart
    # =========================================================

    @staticmethod
    def get_user_cart(
        user,
    ):

        cart, created = (
            Cart.objects.get_or_create(
                user=user,
                defaults={
                    "session_key": None,
                },
            )
        )

        return cart

    # =====================================================
    # Get Guest Cart
    # =====================================================

    @staticmethod
    def get_guest_cart(
        session_key,
    ):

        cart, created = (
            Cart.objects.get_or_create(
                session_key=session_key,
            )
        )

        return cart

    # =====================================================
    # Check Inventory
    # =====================================================

    @staticmethod
    def check_inventory(
        variant,
        quantity,
    ):

        return (
            quantity <= variant.stock
        )

    # =====================================================
    # Add Item
    # =====================================================

    @classmethod
    @transaction.atomic
    def add_item(
        cls,
        cart,
        variant,
        quantity=1,
        logger=None,
        log_context=None,
    ):

        if not cls.check_inventory(
            variant,
            quantity,
        ):

            raise custom_exceptions.InventoryException()

        item, created = (
            CartItem.objects.get_or_create(
                cart=cart,
                variant=variant,
                defaults={
                    "quantity": quantity,
                }
            )
        )

        if not created:

            new_quantity = (
                item.quantity
                +
                quantity
            )

            if not cls.check_inventory(
                variant,
                new_quantity,
            ):

                raise custom_exceptions.InventoryException()

            item.quantity = (
                new_quantity
            )

            item.save(
                update_fields=[
                    "quantity",
                    "updated_date",
                ]
            )

        if logger:

            logger(
                event="CART_ITEM_ADDED",
                object_id=item.pk,
                object_repr=str(item),
                changes={
                    "variant": {
                        "id": variant.pk,
                        "repr": str(variant),
                    },

                    "quantity": quantity,
                },
                **(log_context or {}),
            )

        return item

    # =====================================================
    # Update Quantity
    # =====================================================

    @classmethod
    @transaction.atomic
    def update_quantity(
        cls,
        item,
        quantity,
        logger=None,
        log_context=None,
    ):

        if not cls.check_inventory(
            item.variant,
            quantity,
        ):

            raise custom_exceptions.InventoryException()

        old_quantity = item.quantity

        item.quantity = quantity

        item.save(
            update_fields=[
                "quantity",
                "updated_date",
            ]
        )

        if logger:

            logger(
                event="CART_ITEM_UPDATED",
                object_id=item.pk,
                object_repr=str(item),
                changes={
                    "quantity": {
                        "old": old_quantity,
                        "new": quantity,
                    }
                },
                **(log_context or {}),
            )

        return item

    # =====================================================
    # Remove Item
    # =====================================================

    @staticmethod
    def remove_item(
        item,
        logger=None,
        log_context=None,
    ):

        if logger:

            logger(
                event="CART_ITEM_REMOVED",
                object_id=item.pk,
                object_repr=str(item),
                changes={
                    "quantity": item.quantity,
                    "variant": str(item.variant),
                },
                **(log_context or {}),
            )

        item.delete()

    # =====================================================
    # Calculate Item Total
    # =====================================================

    @staticmethod
    def item_total(
        item,
    ):

        return (
            item.variant.final_price
            *
            item.quantity
        )

    # =====================================================
    # Calculate Cart Total
    # =====================================================

    @classmethod
    def cart_total(
        cls,
        cart,
    ):

        total = 0

        for item in cart.items.select_related(
            "variant",
        ):

            total += cls.item_total(
                item
            )

        return total

    # =====================================================
    # Count Items
    # =====================================================

    @staticmethod
    def count_items(
        cart,
    ):

        return (
            cart.items.count()
        )

    # =====================================================
    # Guest Cart Count Items
    # =====================================================

    @staticmethod
    def get_guest_cart_items_count(
        session_key,
    ):

        return (
            CartItem.objects
            .filter(
                cart__session_key=session_key,
            )
            .count()
        )

    # =====================================================
    # Merge Guest Cart
    # =====================================================

    @classmethod
    @transaction.atomic
    def merge_guest_cart(
        cls,
        user,
        session_key,
        logger=None,
        log_context=None,
    ):

        guest_cart = (
            Cart.objects
            .filter(
                session_key=session_key,
            )
            .prefetch_related(
                "items__variant",
            )
            .first()
        )

        if not guest_cart:

            return cls.get_user_cart(
                user
            )

        user_cart = (
            cls.get_user_cart(
                user
            )
        )

        changes = {

            "guest_cart": {
                "id": guest_cart.pk,
                "repr": str(guest_cart),
            },

            "user_cart": {
                "id": user_cart.pk,
                "repr": str(user_cart),
            },

            "items": [],
        }

        merged_count = 0

        for item in guest_cart.items.all():

            stock = (
                item.variant.stock
            )

            user_item = (
                CartItem.objects
                .filter(
                    cart=user_cart,
                    variant=item.variant,
                )
                .first()
            )

            user_quantity = (
                user_item.quantity
                if user_item
                else 0
            )

            guest_quantity = (
                item.quantity
            )

            requested_quantity = (
                user_quantity
                +
                guest_quantity
            )

            item_change = {

                "variant": {
                    "id": item.variant.pk,
                    "repr": str(item.variant),
                },

                "guest_quantity": guest_quantity,

                "user_quantity": user_quantity,

                "requested_quantity": requested_quantity,

                "stock": stock,
            }

            # =================================================
            # No Inventory
            # =================================================

            if stock == 0:

                item_change["status"] = (
                    "removed"
                )

                item_change["reason"] = (
                    "out_of_stock"
                )

                item_change["new_quantity"] = (
                    user_quantity
                )

                changes["items"].append(
                    item_change
                )

                continue

            # =================================================
            # User Cart Already Has Enough Quantity
            # =================================================

            if (
                user_item
                and
                user_quantity >= stock
            ):

                item_change["status"] = (
                    "not_merged"
                )

                item_change["reason"] = (
                    "user_quantity_already_at_stock"
                )

                item_change["new_quantity"] = (
                    user_quantity
                )

                changes["items"].append(
                    item_change
                )

                continue

            # =================================================
            # Calculate Final Quantity
            # =================================================

            final_quantity = min(
                requested_quantity,
                stock,
            )

            item_change["new_quantity"] = (
                final_quantity
            )

            # =================================================
            # Create User Cart Item
            # =================================================

            if not user_item:

                user_item = (
                    CartItem.objects.create(
                        cart=user_cart,
                        variant=item.variant,
                        quantity=min(
                            guest_quantity,
                            stock,
                        ),
                    )
                )

                final_quantity = (
                    user_item.quantity
                )

                item_change["new_quantity"] = (
                    final_quantity
                )

            # =================================================
            # Update Existing User Cart Item
            # =================================================

            else:

                user_item.quantity = (
                    final_quantity
                )

                user_item.save(
                    update_fields=[
                        "quantity",
                        "updated_date",
                    ]
                )

            # =================================================
            # Merge Status
            # =================================================

            if final_quantity < requested_quantity:

                item_change["status"] = (
                    "partially_merged"
                )

                item_change["reason"] = (
                    "insufficient_inventory"
                )

            else:

                item_change["status"] = (
                    "merged"
                )

            changes["items"].append(
                item_change
            )

            merged_count += 1

        # =====================================================
        # Delete Guest Cart
        # =====================================================

        guest_cart.delete()

        # =====================================================
        # Log
        # =====================================================

        if logger:

            logger(
                event="GUEST_CART_MERGED",
                object_id=user_cart.pk,
                object_repr=str(user_cart),
                changes={
                    **changes,
                    "merged_items_count": merged_count,
                },
                **(log_context or {}),
            )

        return user_cart

    # =====================================================
    # Merge Guest Cart With Strategy
    # =====================================================

    @classmethod
    def merge_guest_cart_with_strategy(
        cls,
        user,
        session_key,
        logger=None,
        log_context=None,
    ):

        count = (
            cls.get_guest_cart_items_count(
                session_key
            )
        )

        if count > settings.MERGE_GUEST_CART_CELERY_THRESHOLD:

            from cart.tasks import merge_guest_cart_task

            transaction.on_commit(
                lambda: merge_guest_cart_task.delay(
                    user_id=user.pk,
                    session_key=session_key,
                )
            )

            return "queued"

        return cls.merge_guest_cart(
            user=user,
            session_key=session_key,
            logger=logger,
            log_context=log_context,
        )

    # =====================================================
    # Clear Cart
    # =====================================================

    @classmethod
    @transaction.atomic
    def clear_cart(
        cls,
        user=None,
        session_key=None,
        logger=None,
        log_context=None,
    ):

        cart = cls.get_cart(
            user=user,
            session_key=session_key,
        )

        deleted_count, _ = (
            cart.items.all().delete()
        )

        if logger:

            logger(
                event="CART_CLEARED",
                object_id=cart.pk,
                object_repr=str(cart),
                changes={
                    "deleted_items_count": (
                        deleted_count
                    ),
                },
                **(log_context or {}),
            )

        return cart
