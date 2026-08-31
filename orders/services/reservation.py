from datetime import (
    timedelta,
)

from django.conf import (
    settings,
)

from django.db import (
    transaction,
)

from django.db.models import (
    Sum,
)

from django.utils import (
    timezone,
)

from products.models import (
    ProductVariant,
)

from ..enums import (
    ReservationStatus,
)

from ..models import (
    Reservation,
)

from .state_machines import (
    ReservationStateMachine,
)

from .. import (
    custom_exceptions,
)


class ReservationService:

    # =====================================================
    # Available Stock
    # =====================================================

    @staticmethod
    def get_available_stock(
        variant,
    ):

        now = timezone.now()

        active_reserved = (
            Reservation.objects
            .filter(
                variant=variant,
                status=ReservationStatus.ACTIVE,
                expires_date__gt=now,
            )
            .aggregate(
                total=Sum(
                    "quantity",
                ),
            )
            ["total"]
            or 0
        )

        return (
            variant.stock
            - active_reserved
        )

    # =====================================================
    # Create Reservation - Internal
    # =====================================================

    @classmethod
    def _create_reservation(
        cls,
        variant,
        quantity,
        expires_date,
        order=None,
        availability_request=None,
        payment_attempt=None,
    ):

        # -------------------------------------------------
        # Validate Quantity
        # -------------------------------------------------

        if quantity <= 0:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "تعداد رزرو باید "
                        "بیشتر از صفر باشد."
                    ),
                )
            )

        # -------------------------------------------------
        # Lock Variant
        # -------------------------------------------------

        variant = (
            ProductVariant.objects
            .select_for_update()
            .filter(
                pk=variant.pk,
            )
            .first()
        )

        if not variant:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "کالای مورد نظر "
                        "یافت نشد."
                    ),
                )
            )

        # -------------------------------------------------
        # Validate Variant
        # -------------------------------------------------

        if not variant.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این تنوع محصول "
                        "فعال نیست."
                    ),
                )
            )

        if not variant.product.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این محصول فعال نیست."
                    ),
                )
            )

        # -------------------------------------------------
        # Check Available Stock
        # -------------------------------------------------

        available_quantity = (
            cls.get_available_stock(
                variant=variant,
            )
        )

        if quantity > available_quantity:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        f"موجودی «{variant}» "
                        f"کافی نیست. "
                        f"موجودی قابل رزرو: "
                        f"{available_quantity}"
                    ),
                )
            )

        # -------------------------------------------------
        # Create Reservation
        # -------------------------------------------------

        reservation = (
            Reservation.objects.create(
                order=order,

                availability_request=(
                    availability_request
                ),

                payment_attempt=(
                    payment_attempt
                ),

                variant=variant,

                quantity=quantity,

                status=(
                    ReservationStatus.ACTIVE
                ),

                expires_date=(
                    expires_date
                ),
            )
        )

        return reservation

    # =====================================================
    # Create Order Reservations
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_order_reservations(
        cls,
        order,
        items,
        payment_attempt=None,
    ):

        # -------------------------------------------------
        # Expire Old Reservations
        # -------------------------------------------------

        cls.expire_expired()

        # -------------------------------------------------
        # Payment Reservation Expiration
        # -------------------------------------------------

        expiration_minutes = getattr(
            settings,
            "ORDERS_RESERVATION_EXPIRATION_MINUTES",
            15,
        )

        expires_date = (
            timezone.now()
            + timedelta(
                minutes=expiration_minutes,
            )
        )

        reservations = []

        # -------------------------------------------------
        # Create Reservation For Each Item
        # -------------------------------------------------

        for item in items:

            reservation = (
                cls._create_reservation(
                    variant=item.variant,
                    quantity=item.quantity,
                    expires_date=expires_date,
                    order=order,
                    payment_attempt=(
                        payment_attempt
                    ),
                )
            )

            reservations.append(
                reservation,
            )

        return reservations

    # =====================================================
    # Create Availability Reservation
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_availability_reservation(
        cls,
        availability_request,
        variant,
        quantity,
    ):

        # -------------------------------------------------
        # Expire Old Reservations
        # -------------------------------------------------

        cls.expire_expired()

        # -------------------------------------------------
        # Availability Reservation Expiration
        # -------------------------------------------------

        expiration_hours = getattr(
            settings,
            "AVAILABILITY_REQUEST_RESERVATION_EXPIRATION_HOURS",
            24,
        )

        expires_date = (
            timezone.now()
            + timedelta(
                hours=expiration_hours,
            )
        )

        # -------------------------------------------------
        # Create Reservation
        # -------------------------------------------------

        return (
            cls._create_reservation(
                variant=variant,
                quantity=quantity,
                expires_date=expires_date,
                availability_request=(
                    availability_request
                ),
            )
        )

    # =====================================================
    # Get Active Availability Reservation
    # =====================================================

    @classmethod
    def get_active_availability_reservation(
        cls,
        availability_request,
    ):

        now = timezone.now()

        return (
            Reservation.objects
            .select_for_update()
            .filter(
                availability_request=(
                    availability_request
                ),
                status=(
                    ReservationStatus.ACTIVE
                ),
                expires_date__gt=now,
            )
            .first()
        )

    # =====================================================
    # Reuse Availability Reservation Attached To Order
    # =====================================================

    @classmethod
    @transaction.atomic
    def reuse_order_availability_reservation(
        cls,
        order,
        payment_attempt,
    ):

        reservation = (
            Reservation.objects
            .select_for_update()
            .filter(
                order=order,
                availability_request__isnull=False,
                status=ReservationStatus.ACTIVE,
                expires_date__gt=timezone.now(),
            )
            .first()
        )

        if not reservation:

            return None

        # -------------------------------------------------
        # Lock Variant
        # -------------------------------------------------

        variant = (
            ProductVariant.objects
            .select_for_update()
            .get(
                pk=reservation.variant_id,
            )
        )

        # -------------------------------------------------
        # Payment Reservation Expiration
        # -------------------------------------------------

        expiration_minutes = getattr(
            settings,
            "ORDERS_RESERVATION_EXPIRATION_MINUTES",
            15,
        )

        expires_date = (
            timezone.now()
            + timedelta(
                minutes=expiration_minutes,
            )
        )

        # -------------------------------------------------
        # Transfer To Payment
        # -------------------------------------------------

        reservation.payment_attempt = (
            payment_attempt
        )

        reservation.expires_date = (
            expires_date
        )

        reservation.save(
            update_fields=[
                "payment_attempt",
                "expires_date",
                "updated_date",
            ],
        )

        return reservation

    # =====================================================
    # Finalize Reservations & Deduct Real Stock
    # =====================================================

    @classmethod
    @transaction.atomic
    def finalize_order_reservations(
        cls,
        order,
    ):

        reservations = (
            Reservation.objects
            .select_for_update()
            .filter(
                order=order,
                status=ReservationStatus.ACTIVE,
            )
        )

        if not reservations.exists():

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "هیچ رزرو فعالی برای "
                        "این سفارش یافت نشد یا "
                        "رزرو منقضی شده است."
                    ),
                )
            )

        for reservation in reservations:

            variant = (
                ProductVariant.objects
                .select_for_update()
                .get(
                    pk=reservation.variant_id,
                )
            )

            if (
                variant.stock
                < reservation.quantity
            ):

                raise (
                    custom_exceptions
                    .InventoryException(
                        detail=(
                            f"خطا در کسر موجودی؛ "
                            f"موجودی انبار برای "
                            f"«{variant}» ناکافی است."
                        ),
                    )
                )

            variant.stock -= (
                reservation.quantity
            )

            variant.save(
                update_fields=[
                    "stock",
                    "updated_date",
                ],
            )

            ReservationStateMachine.transition(
                reservation_id=reservation.id,
                target_status=(
                    ReservationStatus.FINALIZED
                ),
            )

    # =====================================================
    # Release Reservations For Failed Payment
    # =====================================================

    @classmethod
    @transaction.atomic
    def release_payment_reservations(
        cls,
        payment_attempt,
    ):

        reservations = (
            Reservation.objects
            .select_for_update()
            .filter(
                payment_attempt=payment_attempt,
                status=(
                    ReservationStatus.ACTIVE
                ),
            )
        )

        for reservation in reservations:

            ReservationStateMachine.transition(
                reservation_id=reservation.id,
                target_status=(
                    ReservationStatus.RELEASED
                ),
            )

    # =====================================================
    # Expire Reservations Batch
    # =====================================================

    @classmethod
    @transaction.atomic
    def expire_expired(
        cls,
    ):

        now = timezone.now()

        expired_reservations = (
            Reservation.objects
            .select_for_update()
            .filter(
                status=ReservationStatus.ACTIVE,
                expires_date__lte=now,
            )
        )

        count = 0

        for reservation in expired_reservations:

            ReservationStateMachine.transition(
                reservation_id=reservation.id,
                target_status=(
                    ReservationStatus.EXPIRED
                ),
            )

            count += 1

        return count

    # =====================================================
    # Attach Availability Reservation To Order
    # =====================================================

    @classmethod
    @transaction.atomic
    def attach_availability_reservation_to_order(
        cls,
        order,
        availability_request,
    ):

        reservation = (
            cls.get_active_availability_reservation(
                availability_request=(
                    availability_request
                ),
            )
        )

        if not reservation:

            return None

        reservation.order = order

        reservation.save(
            update_fields=[
                "order",
                "updated_date",
            ],
        )

        return reservation
