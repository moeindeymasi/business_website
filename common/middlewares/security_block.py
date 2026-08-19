from django.http import JsonResponse

from common.utils.throttle_logger import get_client_ip
from common.utils.security_block import (
    is_ip_blocked,
    is_username_blocked,
    USERNAME_BLOCK_SCOPES,
)


# ==================================================
# URL NAME → SECURITY SCOPE
# ==================================================

USERNAME_SCOPE_BY_URL_NAME = {
    "login": "login",
    "password-reset": "password_reset",
}


class SecurityBlockMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        ip = get_client_ip(request)

        # ==================================================
        # IP BLOCK
        # ==================================================

        if is_ip_blocked(ip):

            return JsonResponse(
                {
                    "success": False,
                    "status_code": 403,
                    "code": "temporarily_blocked",
                    "detail": (
                        "دسترسی شما به صورت موقت محدود شده است."
                    ),
                },
                status=403,
            )

        # ==================================================
        # USERNAME BLOCK
        # ==================================================

        resolver_match = getattr(
            request,
            "resolver_match",
            None,
        )

        if resolver_match:

            scope = USERNAME_SCOPE_BY_URL_NAME.get(
                resolver_match.url_name
            )

            if scope in USERNAME_BLOCK_SCOPES:

                username = request.data.get(
                    "username"
                )

                if is_username_blocked(username):

                    return JsonResponse(
                        {
                            "success": False,
                            "status_code": 403,
                            "code": "temporarily_blocked",
                            "detail": (
                                "دسترسی این حساب به صورت "
                                "موقت محدود شده است."
                            ),
                        },
                        status=403,
                    )

        return self.get_response(request)
