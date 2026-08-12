from celery import (
    shared_task,
)

from django.db.models import (
    F,
)

from common.utils.logger import (
    log_celery,
)

from .models import (
    SMSLog,
    SMSLogItem,
)

from .services import (
    SmsService,
)


# =========================================================
# Phone Mask
# =========================================================

def mask_phone(
    phone,
):

    if len(phone) < 7:

        return phone

    return (
        f"{phone[:4]}"
        f"*****"
        f"{phone[-2:]}"
    )


# =========================================================
# Send Single SMS
# =========================================================

@shared_task(
    rate_limit="30/s",
)
def send_single_sms(
    item_id,
    correlation_id=None,
):

    try:

        item = (
            SMSLogItem.objects
            .select_related(
                "log",
            )
            .get(
                pk=item_id,
            )
        )

    except SMSLogItem.DoesNotExist:

        log_celery(
            event="SMS_ITEM_NOT_FOUND",
            task="send_single_sms",
            level="error",
            item_id=item_id,
            correlation_id=correlation_id,
        )

        return

    log = item.log

    # =====================================================
    # Already Sent
    # =====================================================

    if (
        item.success
        or item.provider_message_id
        or item.error
    ):

        log_celery(
            event="SMS_ALREADY_SENT",
            task="send_single_sms",
            level="warning",
            item_id=item.id,
            phone=mask_phone(
                item.phone
            ),
            correlation_id=correlation_id,
        )

        return

    # =====================================================
    # Phone Validation
    # =====================================================

    if not SmsService.is_valid_phone(
        item.phone
    ):

        item.success = False

        item.error = (
            "شماره موبایل معتبر نیست."
        )

        item.save(
            update_fields=[
                "success",
                "error",
            ],
        )

        (
            SMSLog.objects
            .filter(
                pk=log.pk,
            )
            .update(
                failed_count=(
                    F("failed_count") + 1
                )
            )
        )

        log_celery(
            event="SMS_INVALID_PHONE",
            task="send_single_sms",
            level="warning",
            item_id=item.id,
            phone=mask_phone(
                item.phone
            ),
            correlation_id=correlation_id,
        )

        return

    # =====================================================
    # Send SMS
    # =====================================================

    try:

        result = SmsService.send(
            item.phone,
            log.message,
        )

        item.success = result[
            "success"
        ]

        item.provider_message_id = (
            result[
                "provider_message_id"
            ]
        )

        item.error = result[
            "error"
        ]

    except Exception as exc:

        log_celery(
            event="SMS_SEND_FAILED",
            task="send_single_sms",
            level="error",
            exception=exc,
            item_id=item.id,
            correlation_id=correlation_id,
        )

        item.success = False

        item.error = str(exc)

    item.save(
        update_fields=[
            "success",
            "provider_message_id",
            "error",
        ],
    )

    # =====================================================
    # Result
    # =====================================================

    if item.success:

        (
            SMSLog.objects
            .filter(
                pk=log.pk,
            )
            .update(
                success_count=(
                    F("success_count") + 1
                )
            )
        )

        log_celery(
            event="SMS_SENT",
            task="send_single_sms",
            item_id=item.id,
            phone=mask_phone(
                item.phone
            ),
            provider_message_id=(
                item.provider_message_id
            ),
            correlation_id=correlation_id,
        )

    else:

        (
            SMSLog.objects
            .filter(
                pk=log.pk,
            )
            .update(
                failed_count=(
                    F("failed_count") + 1
                )
            )
        )

        log_celery(
            event="SMS_PROVIDER_REJECTED",
            task="send_single_sms",
            level="warning",
            item_id=item.id,
            phone=mask_phone(
                item.phone
            ),
            error=item.error,
            correlation_id=correlation_id,
        )


# =========================================================
# Send Bulk SMS
# =========================================================

@shared_task
def send_bulk_sms(
    log_id,
    correlation_id=None,
):
    """
    فقط تمام پیام‌ها را
    در صف Celery قرار می‌دهد.
    """

    try:

        log = (
            SMSLog.objects
            .get(
                pk=log_id,
            )
        )

    except SMSLog.DoesNotExist:

        log_celery(
            event="BULK_SMS_NOT_FOUND",
            task="send_bulk_sms",
            level="error",
            log_id=log_id,
            correlation_id=correlation_id,
        )

        return

    log_celery(
        event="BULK_SMS_QUEUE_STARTED",
        task="send_bulk_sms",
        log_id=log.id,
        total=log.items.count(),
        correlation_id=correlation_id,
    )

    # =====================================================
    # Queue Items
    # =====================================================

    for item in log.items.all():

        send_single_sms.delay(
            item.id,
            correlation_id=correlation_id,
        )

    log_celery(
        event="BULK_SMS_QUEUE_FINISHED",
        task="send_bulk_sms",
        log_id=log.id,
        queued=log.items.count(),
        correlation_id=correlation_id,
    )
