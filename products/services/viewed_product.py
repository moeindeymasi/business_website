from django.db import (
    transaction,
)

from django.utils import (
    timezone,
)

from ..models import (
    Product,
    ViewedProduct,
)


class ViewedProductService:

    MAX_VIEWED_PRODUCTS = 30

    # =========================================================
    # Get Session Key
    # =========================================================

    @staticmethod
    def get_session_key(
        request,
    ):

        if not request.session.session_key:

            request.session.create()

        return (
            request.session.session_key
        )

    # =========================================================
    # Record Product View
    # =========================================================

    @classmethod
    def record_view(
        cls,
        request,
        product,
        logger=None,
        log_context=None,
    ):

        # =====================================================
        # Authenticated User
        # =====================================================

        if request.user.is_authenticated:

            viewed_product, created = (
                ViewedProduct.objects.update_or_create(
                    user=request.user,
                    product=product,
                    defaults={
                        "viewed_date": timezone.now(),
                    },
                )
            )

            if logger:

                logger(
                    event=(
                        "PRODUCT_VIEWED"
                        if created
                        else "PRODUCT_VIEW_UPDATED"
                    ),
                    object_id=viewed_product.pk,
                    object_repr=str(viewed_product),
                    changes={
                        "product": {
                            "id": product.pk,
                            "repr": str(product),
                        },
                        "created": created,
                        "viewed_date": (
                            viewed_product.viewed_date
                        ),
                    },
                    **(log_context or {}),
                )

            cls.cleanup_user(
                user=request.user,
            )

            return viewed_product

        # =====================================================
        # Guest User
        # =====================================================

        session_key = (
            cls.get_session_key(
                request,
            )
        )

        viewed_product, created = (
            ViewedProduct.objects.update_or_create(
                session_key=session_key,
                product=product,
                defaults={
                    "viewed_date": timezone.now(),
                },
            )
        )

        if logger:

            logger(
                event=(
                    "PRODUCT_VIEWED"
                    if created
                    else "PRODUCT_VIEW_UPDATED"
                ),
                object_id=viewed_product.pk,
                object_repr=str(viewed_product),
                changes={
                    "product": {
                        "id": product.pk,
                        "repr": str(product),
                    },
                    "created": created,
                    "viewed_date": (
                        viewed_product.viewed_date
                    ),
                },
                **(log_context or {}),
            )

        cls.cleanup_session(
            session_key=session_key,
        )

        return viewed_product

    # =========================================================
    # Get Viewed Products
    # =========================================================

    @classmethod
    def get_viewed_products(
        cls,
        request,
    ):

        # =====================================================
        # Authenticated User
        # =====================================================

        if request.user.is_authenticated:

            return (
                Product.objects
                .filter(
                    is_active=True,
                    viewed_sessions__user=(
                        request.user
                    ),
                )
                .order_by(
                    "-viewed_sessions__viewed_date",
                )
                .distinct()
            )

        # =====================================================
        # Guest User
        # =====================================================

        session_key = (
            cls.get_session_key(
                request,
            )
        )

        return (
            Product.objects
            .filter(
                is_active=True,
                viewed_sessions__session_key=(
                    session_key
                ),
            )
            .order_by(
                "-viewed_sessions__viewed_date",
            )
            .distinct()
        )

    # =========================================================
    # Cleanup User
    # =========================================================

    @classmethod
    def cleanup_user(
        cls,
        user,
    ):

        viewed_ids = (
            ViewedProduct.objects
            .filter(
                user=user,
            )
            .order_by(
                "-viewed_date",
            )
            .values_list(
                "id",
                flat=True,
            )
        )

        ids_to_delete = list(
            viewed_ids[
                cls.MAX_VIEWED_PRODUCTS:
            ]
        )

        if ids_to_delete:

            ViewedProduct.objects.filter(
                id__in=ids_to_delete,
            ).delete()

    # =========================================================
    # Cleanup Session
    # =========================================================

    @classmethod
    def cleanup_session(
        cls,
        session_key,
    ):

        viewed_ids = (
            ViewedProduct.objects
            .filter(
                session_key=session_key,
            )
            .order_by(
                "-viewed_date",
            )
            .values_list(
                "id",
                flat=True,
            )
        )

        ids_to_delete = list(
            viewed_ids[
                cls.MAX_VIEWED_PRODUCTS:
            ]
        )

        if ids_to_delete:

            ViewedProduct.objects.filter(
                id__in=ids_to_delete,
            ).delete()

    # =========================================================
    # Merge Session To User
    # =========================================================

    @classmethod
    @transaction.atomic
    def merge_session_to_user(
        cls,
        user,
        session_key,
        logger=None,
        log_context=None,
    ):

        if not session_key:

            return

        print(
            "MERGE CALLED",
            user,
            session_key,
        )

        viewed_products = (
            ViewedProduct.objects
            .filter(
                session_key=session_key,
            )
            .select_related(
                "product",
            )
            .order_by(
                "-viewed_date",
            )
        )

        changes = {

            "session": {
                "session_key": session_key,
            },

            "user": {
                "id": user.pk,
                "repr": str(user),
            },

            "items": [],
        }

        merged_count = 0
        updated_count = 0
        deleted_count = 0

        # =====================================================
        # Merge Each Viewed Product
        # =====================================================

        for viewed_product in viewed_products:

            existing = (
                ViewedProduct.objects
                .filter(
                    user=user,
                    product=(
                        viewed_product.product
                    ),
                )
                .first()
            )

            item_change = {

                "product": {
                    "id": (
                        viewed_product.product_id
                    ),
                    "repr": (
                        str(
                            viewed_product.product
                        )
                    ),
                },

                "session_viewed_date": (
                    viewed_product.viewed_date
                ),
            }

            # =================================================
            # User Already Viewed Product
            # =================================================

            if existing:

                item_change["user_viewed_date"] = (
                    existing.viewed_date
                )

                # -------------------------------------------------
                # Session View Is Newer
                # -------------------------------------------------

                print(
                    "SESSION DATE:",
                    viewed_product.viewed_date,
                    type(viewed_product.viewed_date)
                )

                print(
                    "USER DATE:",
                    existing.viewed_date,
                    type(existing.viewed_date)
                )

                if (
                    viewed_product.viewed_date
                    >
                    existing.viewed_date
                ):

                    old_viewed_date = (
                        existing.viewed_date
                    )

                    existing.viewed_date = (
                        viewed_product.viewed_date
                    )

                    existing.save(
                        update_fields=[
                            "viewed_date",
                        ],
                    )

                    viewed_product.delete()

                    item_change["status"] = (
                        "updated"
                    )

                    item_change["reason"] = (
                        "session_view_is_newer"
                    )

                    item_change["old_viewed_date"] = (
                        old_viewed_date
                    )

                    item_change["new_viewed_date"] = (
                        existing.viewed_date
                    )

                    updated_count += 1
                    deleted_count += 1

                # -------------------------------------------------
                # User View Is Newer
                # -------------------------------------------------

                else:

                    viewed_product.delete()

                    item_change["status"] = (
                        "not_updated"
                    )

                    item_change["reason"] = (
                        "user_view_is_newer"
                    )

                    deleted_count += 1

                changes["items"].append(
                    item_change
                )

                continue

            # =================================================
            # Move Session View To User
            # =================================================

            viewed_product.user = user
            viewed_product.session_key = None

            viewed_product.save(
                update_fields=[
                    "user",
                    "session_key",
                ],
            )

            item_change["status"] = (
                "merged"
            )

            item_change["reason"] = (
                "session_view_moved_to_user"
            )

            changes["items"].append(
                item_change
            )

            merged_count += 1

        # =====================================================
        # Cleanup User History
        # =====================================================

        cls.cleanup_user(
            user=user,
        )

        # =====================================================
        # Log
        # =====================================================

        if logger:

            logger(
                event="VIEWED_PRODUCTS_MERGED",
                object_id=user.pk,
                object_repr=str(user),
                changes={
                    **changes,

                    "merged_items_count": (
                        merged_count
                    ),

                    "updated_items_count": (
                        updated_count
                    ),

                    "deleted_session_items_count": (
                        deleted_count
                    ),
                },
                **(log_context or {}),
            )
