from django.conf import (
    settings,
)

from django.db import (
    transaction,
)

from common.utils.logger import (
    log_orders,
)

from ..enums import (
    AvailabilityRequestStatus,
    ReservationStatus,
)

from ..models import (
    AvailabilityRequest,
)

from .state_machines import (
    AvailabilityRequestStateMachine,
    ReservationStateMachine,
)

from ..sms.services import (
    SmsService,
)

from .reservation import (
    ReservationService,
)

from .. import (
    custom_exceptions,
)


class AvailabilityService:

    # =====================================================
    # Create Request
    # =====================================================

    @classmethod
    @transaction.atomic
    def create_request(
        cls,
        user,
        variant,
        requested_quantity,
        note=None,
    ):

        request_obj = (
            AvailabilityRequest.objects.create(
                user=user,
                variant=variant,
                quantity=requested_quantity,
                status=(
                    AvailabilityRequestStatus.PENDING
                ),
                note=note,
            )
        )

        log_orders(
            event="AVAILABILITY_REQUEST_CREATED",
            object_id=request_obj.pk,
            object_repr=str(request_obj),
            changes={
                "status": {
                    "old": None,
                    "new": str(
                        AvailabilityRequestStatus.PENDING
                    ),
                },
                "quantity": {
                    "old": None,
                    "new": requested_quantity,
                },
            },
        )

        return request_obj

    # =====================================================
    # Approve Request & Create Reservation
    # =====================================================

    @classmethod
    @transaction.atomic
    def approve_request(
        cls,
        request_id,
        approved_quantity,
        admin_note=None,
    ):

        # -------------------------------------------------
        # Lock Request
        # -------------------------------------------------

        request_obj = (
            AvailabilityRequest.objects
            .select_for_update()
            .select_related(
                "variant",
                "variant__product",
            )
            .filter(
                pk=request_id,
            )
            .first()
        )

        if not request_obj:

            raise (
                custom_exceptions
                .AvailabilityRequestNotFoundException()
            )

        # -------------------------------------------------
        # Validate Quantity
        # -------------------------------------------------

        if approved_quantity <= 0:

            raise (
                custom_exceptions
                .OrderValidationException(
                    detail=(
                        "تعداد تایید شده باید "
                        "بیشتر از صفر باشد."
                    ),
                )
            )

        # -------------------------------------------------
        # Validate Variant
        # -------------------------------------------------

        if not request_obj.variant.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این تنوع محصول فعال نیست."
                    ),
                )
            )

        if not request_obj.variant.product.is_active:

            raise (
                custom_exceptions
                .InventoryException(
                    detail=(
                        "این محصول فعال نیست."
                    ),
                )
            )

        old_status = (
            request_obj.status
        )

        old_approved_quantity = (
            request_obj.approved_quantity
        )

        # -------------------------------------------------
        # Create Availability Reservation
        # -------------------------------------------------

        reservation = (
            ReservationService
            .create_availability_reservation(
                availability_request=(
                    request_obj
                ),
                variant=(
                    request_obj.variant
                ),
                quantity=approved_quantity,
            )
        )

        # -------------------------------------------------
        # Save Approval Data
        # -------------------------------------------------

        request_obj.approved_quantity = (
            approved_quantity
        )

        request_obj.admin_note = (
            admin_note
        )

        request_obj.save(
            update_fields=[
                "approved_quantity",
                "admin_note",
                "updated_date",
            ],
        )

        # -------------------------------------------------
        # Change State
        # -------------------------------------------------

        AvailabilityRequestStateMachine.transition(
            request_id=request_obj.id,
            target_status=(
                AvailabilityRequestStatus.APPROVED
            ),
        )

        log_orders(
            event="AVAILABILITY_REQUEST_APPROVED",
            object_id=request_obj.pk,
            object_repr=str(request_obj),
            changes={
                "status": {
                    "old": str(old_status),
                    "new": str(
                        AvailabilityRequestStatus.APPROVED
                    ),
                },
                "approved_quantity": {
                    "old": old_approved_quantity,
                    "new": approved_quantity,
                },
                "reservation_id": {
                    "old": None,
                    "new": reservation.pk,
                },
            },
        )

        # -------------------------------------------------
        # Send SMS
        # -------------------------------------------------

        pattern_id = getattr(
            settings,
            "RAYGAN_AVAILABILITY_APPROVED_PATTERN_ID",
            "10001",
        )

        tokens = [
            (
                request_obj
                .variant
                .product
                .title
            ),
            str(
                approved_quantity
            ),
        ]

        transaction.on_commit(
            lambda: cls.notify_user(
                request_obj=request_obj,
                pattern_id=pattern_id,
                tokens=tokens,
            )
        )

        return request_obj

    # =====================================================
    # Reject Request
    # =====================================================

    @classmethod
    @transaction.atomic
    def reject_request(
        cls,
        request_id,
        reason=None,
    ):

        request_obj = (
            AvailabilityRequest.objects
            .select_for_update()
            .select_related(
                "variant",
                "variant__product",
            )
            .filter(
                pk=request_id,
            )
            .first()
        )

        if not request_obj:

            raise (
                custom_exceptions
                .AvailabilityRequestNotFoundException()
            )

        old_status = (
            request_obj.status
        )

        old_approved_quantity = (
            request_obj.approved_quantity
        )

        AvailabilityRequestStateMachine.transition(
            request_id=request_obj.id,
            target_status=(
                AvailabilityRequestStatus.REJECTED
            ),
        )

        request_obj.approved_quantity = 0

        request_obj.save(
            update_fields=[
                "approved_quantity",
                "updated_date",
            ],
        )

        # -------------------------------------------------
        # Release Existing Availability Reservations
        # -------------------------------------------------

        reservations = (
            request_obj.reservations
            .select_for_update()
            .filter(
                status=(
                    ReservationStatus.ACTIVE
                ),
            )
        )

        released_reservation_ids = []

        for reservation in reservations:

            ReservationStateMachine.transition(
                reservation_id=reservation.id,
                target_status=(
                    ReservationStatus.RELEASED
                ),
            )

            released_reservation_ids.append(
                reservation.id
            )

        log_orders(
            event="AVAILABILITY_REQUEST_REJECTED",
            object_id=request_obj.pk,
            object_repr=str(request_obj),
            changes={
                "status": {
                    "old": str(old_status),
                    "new": str(
                        AvailabilityRequestStatus.REJECTED
                    ),
                },
                "approved_quantity": {
                    "old": old_approved_quantity,
                    "new": 0,
                },
                "released_reservation_count": {
                    "old": 0,
                    "new": len(
                        released_reservation_ids
                    ),
                },
            },
        )

        # -------------------------------------------------
        # SMS
        # -------------------------------------------------

        pattern_id = getattr(
            settings,
            "RAYGAN_AVAILABILITY_REJECTED_PATTERN_ID",
            "10002",
        )

        reject_reason = (
            reason
            or "عدم تأمین موجودی"
        )

        tokens = [
            (
                request_obj
                .variant
                .product
                .title
            ),
            reject_reason,
        ]

        transaction.on_commit(
            lambda: cls.notify_user(
                request_obj=request_obj,
                pattern_id=pattern_id,
                tokens=tokens,
            )
        )

        return request_obj

    # =====================================================
    # Direct User Notification
    # =====================================================

    @staticmethod
    def notify_user(
        request_obj,
        pattern_id,
        tokens,
    ):

        user = request_obj.user

        phone = getattr(
            user,
            "phonenumber",
            None,
        )

        if (
            not phone
            or not SmsService.is_valid_phone(
                phone
            )
        ):

            return None

        result = SmsService.send(
            phone=phone,
            pattern_id=pattern_id,
            tokens=tokens,
        )

        return result
