from django.core.cache import cache

from common.utils.logger import log_security


THROTTLE_COUNTER_TIMEOUT = 3600


LOG_THRESHOLDS = {
    1,
    5,
    10,
}


def get_client_ip(request):
    # بعد از کار با nginx باید تغییر کند
    x_forwarded_for = request.META.get(
        "HTTP_X_FORWARDED_FOR"
    )

    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()

    return request.META.get(
        "REMOTE_ADDR"
    )

# وقتی nginx اضافه شد
# def get_client_ip(request):

#     return request.META.get(
#         "HTTP_X_REAL_IP"
#     ) or request.META.get(
#         "REMOTE_ADDR"
#     )


def increment_counter(key):

    count = cache.get(
        key,
        0,
    )

    count += 1

    cache.set(
        key,
        count,
        timeout=THROTTLE_COUNTER_TIMEOUT,
    )

    return count


def should_log(count):

    return (
        count in LOG_THRESHOLDS
        or count % 50 == 0
    )


def log_security_throttle(
    *,
    request,
    event,
    scope,
    wait,
):

    ip = get_client_ip(request)

    # -----------------------------
    # IP Counter
    # -----------------------------

    ip_key = (
        f"security:throttle:{scope}:ip:{ip}"
    )

    ip_attempts = increment_counter(
        ip_key
    )

    # -----------------------------
    # Email Counter
    # فقط برای درخواست‌هایی که ایمیل دارند
    # -----------------------------

    email = request.data.get(
        "email"
    )

    email_attempts = None

    if email:

        email = email.lower().strip()

        email_key = (
            f"security:throttle:{scope}:email:{email}"
        )

        email_attempts = increment_counter(
            email_key
        )

    # -----------------------------
    # جلوگیری از Spam Log
    # -----------------------------

    if not should_log(ip_attempts):

        return

    log_security(
        event=event,
        request=request,
        scope=scope,
        wait=wait,
        attempts=ip_attempts,
        ip_attempts=ip_attempts,
        email=email,
        email_attempts=email_attempts,
        level="warning",
    )
