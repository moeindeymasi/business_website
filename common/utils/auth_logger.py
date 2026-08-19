from django.core.cache import cache

from common.utils.logger import log_security


SECURITY_COUNTER_TIMEOUT = 3600

LOG_THRESHOLDS = {
    1,
    5,
    10,
}


def get_client_ip(request):

    x_forwarded_for = request.META.get(
        "HTTP_X_FORWARDED_FOR"
    )

    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()

    return request.META.get(
        "REMOTE_ADDR"
    )


def increment_counter(key):

    count = cache.get(
        key,
        0,
    )

    count += 1

    cache.set(
        key,
        count,
        timeout=SECURITY_COUNTER_TIMEOUT,
    )

    return count


def should_log(count):

    return (
        count in LOG_THRESHOLDS
        or count % 50 == 0
    )


def log_login_failed(
    *,
    request,
    username=None,
    email=None,
    exception=None,
):
    """
    ثبت تلاش‌های ناموفق ورود فقط در صورت
    رسیدن تعداد تلاش‌ها به Threshold مشخص.
    """

    ip = get_client_ip(request)

    # -----------------------------
    # IP Counter
    # -----------------------------

    ip_key = (
        f"security:auth:login_failed:ip:{ip}"
    )

    ip_attempts = increment_counter(
        ip_key
    )

    # -----------------------------
    # Username Counter
    # -----------------------------

    username_attempts = None

    if username:

        username = username.lower().strip()

        username_key = (
            f"security:auth:login_failed:username:{username}"
        )

        username_attempts = increment_counter(
            username_key
        )

    # -----------------------------
    # جلوگیری از Spam Log
    # -----------------------------

    if not should_log(ip_attempts):

        return

    log_security(
        event="LOGIN_FAILED",
        request=request,
        email=email,
        username=username,
        ip_attempts=ip_attempts,
        username_attempts=username_attempts,
        exception=exception,
        level="warning",
    )


def log_invalid_token(
    *,
    request,
    event="INVALID_TOKEN",
    user=None,
    exception=None,
):
    """
    ثبت تلاش استفاده از Token نامعتبر.
    """

    ip = get_client_ip(request)

    key = (
        f"security:auth:{event}:ip:{ip}"
    )

    attempts = increment_counter(
        key
    )

    if not should_log(attempts):

        return

    log_security(
        event=event,
        request=request,
        user=user,
        ip_attempts=attempts,
        exception=exception,
        level="warning",
    )
