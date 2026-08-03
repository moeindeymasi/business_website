import logging
import time
import json

api_logger = logging.getLogger("api")


def format_details(data: dict) -> str:
    return json.dumps(
        data,
        indent=4,
        ensure_ascii=False,
        default=str,
    )


class RequestLoggingMiddleware:

    IGNORE_PATHS = (
        "/static/",
        "/media/",
        "/admin/",
        "/favicon.ico",
        "/robots.txt",
    )

    IMPORTANT_PATHS = (
        "/api/auth/",
        "/api/orders/",
        "/api/payment/",
        "/api/cart/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # مسیرهایی که اصلا لاگ نمی‌شوند
        if request.path.startswith(self.IGNORE_PATHS):
            return self.get_response(request)

        start = time.perf_counter()

        response = self.get_response(request)

        duration = time.perf_counter() - start

        user = (
            request.user.email
            if getattr(request.user, "is_authenticated", False)
            else "Anonymous"
        )

        status = response.status_code

        # ----------------------------
        # APIهای مهم
        # ----------------------------
        if request.path.startswith(self.IMPORTANT_PATHS):
            context = {
                "USER": user,
                "IP": self.get_client_ip(request),
                "PATH": request.path,
                "METHOD": request.method,
                "STATUS": status,
                "TIME": f"{duration:.3f}s",
                "USER_AGENT": request.META.get("HTTP_USER_AGENT"),
                "BODY": self.sanitize_body(request),
            }
            if context["BODY"] is None:
                context.pop("BODY")

            message = f"""
REQUEST

DETAILS:
{format_details(context)}
"""

        # ----------------------------
        # APIهای عادی
        # ----------------------------
        else:

            message = (
                f"{request.method} "
                f"{request.path} "
                f"{status} "
                f"{duration:.3f}s"
            )

        # ----------------------------
        # سطح لاگ
        # ----------------------------
        if status >= 500:
            api_logger.error(message)

        elif status >= 400:
            api_logger.warning(message)

        else:
            api_logger.info(message)

        return response

    @staticmethod
    def get_client_ip(request):

        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")

        if forwarded:
            return forwarded.split(",")[0].strip()

        return request.META.get("REMOTE_ADDR")

    @staticmethod
    def sanitize_body(request):

        if request.method not in ("POST", "PUT", "PATCH"):
            return None

        try:

            body = request.body.decode("utf-8")

            if not body:
                return None

            data = json.loads(body)

        except Exception:
            return None

        sensitive_fields = {
            "password",
            "password1",
            "password2",
            "old_password",
            "new_password",
            "confirm_password",
            "token",
            "refresh",
            "access",
            "secret",
            "api_key",
            "authorization",
            "client_secret",
            "private_key",
        }

        def mask(obj):

            if isinstance(obj, dict):

                sanitized = {}

                for key, value in obj.items():

                    if key.lower() in sensitive_fields:
                        sanitized[key] = "***"

                    else:
                        sanitized[key] = mask(value)

                return sanitized

            elif isinstance(obj, list):

                return [
                    mask(item)
                    for item in obj
                ]

            return obj

        return mask(data)
