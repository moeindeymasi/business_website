import time

from common.utils.logger import (
    log_api,
    sanitize,
    format_details,
    get_client_ip,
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

        if request.path.startswith(self.IGNORE_PATHS):
            return self.get_response(request)

        start = time.perf_counter()

        response = self.get_response(request)

        duration = time.perf_counter() - start

        status = response.status_code

        user = (
            request.user.email
            if getattr(
                request.user,
                "is_authenticated",
                False
            )
            else "Anonymous"
        )

        # API های مهم
        if request.path.startswith(self.IMPORTANT_PATHS):

            details = {

                "user": user,

                "ip": get_client_ip(
                    request
                ),

                "path": request.path,

                "method": request.method,

                "status": status,

                "duration":
                    f"{duration:.3f}s",

                "user_agent":
                    request.META.get(
                        "HTTP_USER_AGENT",
                        "-"
                ),

                "body":
                    self.sanitize_body(
                        request
                ),
            }

            if details["body"] is None:
                details.pop("body")

            message = (
                "API_REQUEST\n\n"
                f"DETAILS:\n"
                f"{format_details(details)}"
            )

        else:

            message = (
                f"{request.method} "
                f"{request.path} "
                f"{status} "
                f"{duration:.3f}s"
            )

        if status >= 500:

            level = "error"

        elif status >= 400:

            level = "warning"

        else:

            level = "info"

        log_api(
            event="REQUEST",
            request=request,
            status=status,
            duration=f"{duration:.3f}s",
            details=message,
            level=level,
        )

        return response

    @staticmethod
    def sanitize_body(request):

        if request.method not in (
            "POST",
            "PUT",
            "PATCH",
        ):
            return None

        try:

            import json

            body = request.body.decode(
                "utf-8"
            )

            if not body:
                return None

            data = json.loads(body)

        except Exception:

            return None

        return sanitize(data)
