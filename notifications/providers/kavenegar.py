# import codecs

# from django.conf import (
#     settings,
# )

# from kavenegar import (
#     APIException,
#     HTTPException,
#     KavenegarAPI,
# )

# from .base import (
#     BaseSMSProvider,
# )


# # =========================================================
# # Kavenegar Provider
# # =========================================================

# class KavenegarProvider(
#     BaseSMSProvider,
# ):

#     def __init__(self):

#         self.api = KavenegarAPI(
#             settings.KAVENEGAR_API_KEY,
#         )

#     # =====================================================
#     # Send
#     # =====================================================

#     def send(
#         self,
#         phone,
#         message,
#     ):

#         params = {
#             "sender": (
#                 settings.KAVENEGAR_SENDER
#             ),
#             "receptor": phone,
#             "message": message,
#         }

#         try:

#             result = self.api.sms_send(
#                 params
#             )

#             return {
#                 "success": True,
#                 "provider_message_id": str(
#                     result[0]["messageid"]
#                 ),
#                 "error": "",
#             }

#         # =================================================
#         # Kavenegar API Error
#         # =================================================

#         except APIException as e:

#             raw_error = str(e)

#             try:

#                 if (
#                     hasattr(e, "message")
#                     and isinstance(
#                         e.message,
#                         bytes,
#                     )
#                 ):

#                     error_message = (
#                         e.message.decode(
#                             "utf-8"
#                         )
#                     )

#                 else:

#                     # -------------------------------------
#                     # تبدیل متن Unicode Escape
#                     # -------------------------------------

#                     clean_str = (
#                         raw_error
#                         .replace(
#                             "b'",
#                             "",
#                         )
#                         .replace(
#                             "'",
#                             "",
#                         )
#                     )

#                     error_message = (
#                         codecs
#                         .escape_decode(
#                             bytes(
#                                 clean_str,
#                                 "utf-8",
#                             )
#                         )[0]
#                         .decode(
#                             "utf-8"
#                         )
#                     )

#             except Exception:

#                 # -----------------------------------------
#                 # Fallback
#                 # -----------------------------------------

#                 try:

#                     error_message = (
#                         raw_error
#                         .encode(
#                             "utf-8"
#                         )
#                         .decode(
#                             "unicode_escape"
#                         )
#                     )

#                 except Exception:

#                     error_message = (
#                         raw_error
#                     )

#             return {
#                 "success": False,
#                 "provider_message_id": "",
#                 "error": (
#                     f"API Error (412): "
#                     f"{error_message}"
#                 ),
#             }

#         # =================================================
#         # HTTP Error
#         # =================================================

#         except HTTPException as e:

#             return self._error_response(
#                 e,
#                 "خطا در ارتباط با سرور کاوه‌نگار.",
#             )

#         # =================================================
#         # Unknown Error
#         # =================================================

#         except Exception as e:

#             return self._error_response(
#                 e,
#                 "خطای ناشناخته.",
#             )
