from rest_framework.views import exception_handler
from rest_framework.exceptions import (
    ValidationError,
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied,
    NotFound,
    MethodNotAllowed,
    ParseError,
    UnsupportedMediaType,
    Throttled,
)
from common.utils.throttle_logger import log_security_throttle


def error_response(code, detail, status_code, errors=None):
    data = {
        "success": False,
        "status_code": status_code,
        "code": code,
        "detail": detail,
    }

    if errors:
        data["errors"] = errors

    return data


def custom_exception_handler(exc, context):

    response = exception_handler(exc, context)

    if response is None:
        return response

    # -------------------------
    # Validation Error
    # -------------------------
    if isinstance(exc, ValidationError):

        response.data = error_response(
            code="validation_error",
            detail="اطلاعات ارسال‌شده معتبر نیست.",
            status_code=response.status_code,
            errors=response.data,
        )

    # -------------------------
    # Authentication Failed
    # -------------------------
    elif isinstance(exc, AuthenticationFailed):

        response.data = error_response(
            code="authentication_failed",
            detail="ایمیل یا رمز عبور وارد شده صحیح نیست.",
            status_code=response.status_code,
        )

    # -------------------------
    # Not Authenticated
    # -------------------------
    elif isinstance(exc, NotAuthenticated):

        response.data = error_response(
            code="not_authenticated",
            detail="برای انجام این عملیات ابتدا وارد حساب کاربری خود شوید.",
            status_code=response.status_code,
        )

    # -------------------------
    # Permission Denied
    # -------------------------
    elif isinstance(exc, PermissionDenied):

        response.data = error_response(
            code="permission_denied",
            detail="شما اجازه انجام این عملیات را ندارید.",
            status_code=response.status_code,
        )

    # -------------------------
    # Not Found
    # -------------------------
    elif isinstance(exc, NotFound):

        response.data = error_response(
            code="not_found",
            detail="مورد درخواستی پیدا نشد.",
            status_code=response.status_code,
        )

    # -------------------------
    # Method Not Allowed
    # -------------------------
    elif isinstance(exc, MethodNotAllowed):

        response.data = error_response(
            code="method_not_allowed",
            detail=f"متد {exc.method} برای این آدرس مجاز نیست.",
            status_code=response.status_code,
        )

    # -------------------------
    # Parse Error
    # -------------------------
    elif isinstance(exc, ParseError):

        response.data = error_response(
            code="parse_error",
            detail="بدنه درخواست معتبر نیست.",
            status_code=response.status_code,
        )

    # -------------------------
    # Unsupported Media Type
    # -------------------------
    elif isinstance(exc, UnsupportedMediaType):

        response.data = error_response(
            code="unsupported_media_type",
            detail="فرمت داده‌های ارسالی پشتیبانی نمی‌شود.",
            status_code=response.status_code,
        )

    # -------------------------
    # Throttled
    # -------------------------
    elif isinstance(exc, Throttled):

        wait = int(exc.wait or 0)

        response.data = error_response(
            code="throttled",
            detail=f"تعداد درخواست‌های شما بیش از حد مجاز است. لطفاً {wait} ثانیه دیگر دوباره تلاش کنید.",
            status_code=response.status_code,
        )

        request = context.get(
            "request"
        )

        view = context.get(
            "view"
        )

        scope = getattr(
            view,
            "throttle_scope",
            "unknown",
        )

        event = (
            f"{scope.upper()}_THROTTLED"
        )

        log_security_throttle(
            request=request,
            event=event,
            scope=scope,
            wait=wait,
        )

    return response
