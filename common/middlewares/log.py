import json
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

        # -----------------------------
        # Body را قبل از DRF بخوان
        # -----------------------------

        extra = {}

        if request.path.startswith(self.IMPORTANT_PATHS):

            body = self.sanitize_body(request)

            if body is not None:
                extra["body"] = body

        # -----------------------------
        # اجرای View
        # -----------------------------

        response = self.get_response(request)

        duration = time.perf_counter() - start
        status = response.status_code

        # -----------------------------
        # تعیین Level
        # -----------------------------

        if status >= 500:
            level = "error"

        elif status >= 400:
            level = "warning"

        else:
            level = "info"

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

        # فقط JSON
        content_type = request.META.get(
            "CONTENT_TYPE",
            ""
        )

        if "application/json" not in content_type:
            return None

        try:
            body = request.body

            if not body:
                return None

            data = json.loads(
                body.decode("utf-8")
            )

        except (
            UnicodeDecodeError,
            json.JSONDecodeError,
        ):
            return None

        return sanitize(data)
