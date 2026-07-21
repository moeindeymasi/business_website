from celery import shared_task
from .models import SMSLog
from .services import SmsService


@shared_task
def send_bulk_sms(log_id):

    try:
        log = SMSLog.objects.get(pk=log_id)
    except SMSLog.DoesNotExist:
        return f"SMSLog with id {log_id} not found."

    # ارسال پیامک برای هر رکورد
    for item in log.items.all():
        # اگر شماره وارد شده معتبر نباشد درخواستی نفرستیم
        if not SmsService.is_valid_phone(item.phone):
            item.success = False
            item.error = "شماره موبایل معتبر نیست."
            item.save(update_fields=["success", "error"])
            continue

        # اگر در provider مربوطه exception هندل نشد اینجا بگیریمش
        try:
            result = SmsService.send(
                item.phone,
                log.message,
            )

            item.success = result["success"]
            item.provider_message_id = result["provider_message_id"]
            item.error = result["error"]

        except Exception as e:
            item.success = False
            item.error = str(e)

        item.save(
            update_fields=[
                "success",
                "provider_message_id",
                "error",
            ]
        )

    # به روزرسانی آمار کل در SMSLog
    log.success_count = log.items.filter(success=True).count()
    log.failed_count = log.items.filter(success=False).count()

    log.save(update_fields=[
        "success_count",
        "failed_count",
    ])

    return (
        f"SMSLog #{log_id} processed: "
        f"{log.success_count} success, "
        f"{log.failed_count} failed."
    )
