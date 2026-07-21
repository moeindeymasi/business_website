from django.conf import settings
from kavenegar import KavenegarAPI, APIException, HTTPException
from .base import BaseSMSProvider


class KavenegarProvider(BaseSMSProvider):
    def __init__(self):
        self.api = KavenegarAPI(settings.KAVENEGAR_API_KEY)

    def send(self, phone, message):
        params = {
            "sender": settings.KAVENEGAR_SENDER,
            "receptor": phone,
            "message": message,
        }
        try:
            result = self.api.sms_send(params)
            return {
                "success": True,
                "provider_message_id": str(result[0]["messageid"]),
                "error": "",
            }
        except APIException as e:
            raw_error = str(e)

            try:
                if hasattr(e, 'message') and isinstance(e.message, bytes):
                    error_message = e.message.decode('utf-8')
                else:
                    # تبدیل متون یونیکد اسکیپ شده بدون حذف فاصله‌ها
                    # این متد متن b'\xd8...' را مستقیماً به فارسی درست با فاصله تبدیل می‌کند
                    import codecs
                    # حذف لایه‌های متنی اضافه در صورت وجود b''
                    clean_str = raw_error.replace("b'", "").replace("'", "")
                    error_message = codecs.escape_decode(
                        bytes(clean_str, "utf-8"))[0].decode("utf-8")
            except Exception:
                # اگر روش بالا خطا داد، ساختار ساده‌تر را جایگزین می‌کنیم که فاصله‌ها را حفظ کند
                try:
                    error_message = raw_error.encode(
                        'utf-8').decode('unicode_escape')
                except Exception:
                    error_message = raw_error

            return {
                "success": False,
                "provider_message_id": "",
                "error": f"API Error (412): {error_message}",
            }
        except HTTPException as e:
            return self._error_response(
                e,
                "خطا در ارتباط با سرور کاوه‌نگار."
            )

        except Exception as e:
            return self._error_response(
                e,
                "خطای ناشناخته."
            )
