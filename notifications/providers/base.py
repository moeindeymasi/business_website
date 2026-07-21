import traceback
from django.conf import settings


class BaseSMSProvider:

    def send(self, phone, message):
        raise NotImplementedError

    # مشخص کردن ارور هر SMSLogItem
    def _error_response(self, exception, default_message):

        if settings.SHOW_SMS_PROVIDER_ERRORS:
            traceback.print_exc()

            return {
                "success": False,
                "provider_message_id": "",
                "error": repr(exception),
            }

        return {
            "success": False,
            "provider_message_id": "",
            "error": default_message,
        }
