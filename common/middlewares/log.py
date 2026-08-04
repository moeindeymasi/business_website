import time

from common.utils.logger import (
    log_api,
    sanitize,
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

        if status >= 500:
            level = "error"

        elif status >= 400:
            level = "warning"

        else:
            level = "info"

        extra = {}

        # -----------------------------
        # API های مهم
        # -----------------------------

        if request.path.startswith(self.IMPORTANT_PATHS):

            body = self.sanitize_body(request)

            extra = {
                "body": body,
            }

            if body is None:
                extra.pop("body")

        # -----------------------------
        # ثبت لاگ
        # -----------------------------

        log_api(
            event="REQUEST",
            request=request,
            user=request.user,
            status=status,
            duration=f"{duration:.3f}s",
            level=level,
            **extra,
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

            body = request.body.decode("utf-8")

            if not body:
                return None

            import json

            data = json.loads(body)

        except (
            UnicodeDecodeError,
            json.JSONDecodeError,
        ):
            return None

        return sanitize(data)
