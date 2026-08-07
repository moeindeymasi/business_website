from django.core.cache import cache

from common.utils.logger import log_security


PERMISSION_COUNTER_TIMEOUT = 3600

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
        timeout=PERMISSION_COUNTER_TIMEOUT,
    )

    return count


def should_log(count):

    return (
        count in LOG_THRESHOLDS
        or count % 50 == 0
    )


def log_permission_denied(
    *,
    request,
    view=None,
):

    ip = get_client_ip(request)

    # -----------------------------
    # اطلاعات Endpoint
    # -----------------------------

    method = request.method

    view_name = (
        view.__class__.__name__
        if view
        else "unknown"
    )

    # -----------------------------
    # IP Counter
    # -----------------------------

    ip_key = (
        f"security:permission_denied:"
        f"ip:{ip}:"
        f"view:{view_name}:"
        f"method:{method}"
    )

    ip_attempts = increment_counter(
        ip_key
    )

    # -----------------------------
    # User Counter
    # -----------------------------

    user = getattr(
        request,
        "user",
        None,
    )

    user_id = None
    user_attempts = None

    if user and user.is_authenticated:

        user_id = user.pk

        user_key = (
            f"security:permission_denied:"
            f"user:{user_id}:"
            f"view:{view_name}:"
            f"method:{method}"
        )

        user_attempts = increment_counter(
            user_key
        )

    # -----------------------------
    # جلوگیری از Spam Log
    # -----------------------------

    if not should_log(ip_attempts):

        return

    # -----------------------------
    # Security Log
    # -----------------------------

    log_security(
        event="PERMISSION_DENIED",
        request=request,
        user=user,
        view=view_name,
        method=method,
        path=request.path,
        ip=ip,
        user_id=user_id,
        attempts=ip_attempts,
        ip_attempts=ip_attempts,
        user_attempts=user_attempts,
        level="warning",
    )
