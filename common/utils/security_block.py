import hashlib

from django.core.cache import cache

from common.utils.throttle_logger import get_client_ip


BLOCK_TIMEOUT = 60 * 10
VIOLATION_TIMEOUT = 60 * 10


# ==================================================
# IP BLOCK THRESHOLDS
# ==================================================

IP_BLOCK_THRESHOLDS = {
    "login": 5,
    "register": 5,
    "password_reset": 5,
    "password_change": 10,
    "verify_email": 10,
    "resend_verify_email": 5,

    "token_refresh": 10,
    "token_verify": 20,

    "profile_update": 20,

    "ticket_create": 10,
    "ticket_reply": 20,

    "contact_message": 5,

    "admin_action": 20,

    "unknown": 20,
}


# ==================================================
# EMAIL BLOCK
# فقط برای scopeهای واقعاً email محور
# ==================================================

EMAIL_BLOCK_SCOPES = {
    "login",
    "password_reset",
    "verify_email",
    "resend_verify_email",
}


EMAIL_BLOCK_THRESHOLDS = {
    "login": 15,
    "password_reset": 10,
    "verify_email": 15,
    "resend_verify_email": 10,
}


# ==================================================
# IP
# ==================================================

def get_block_key(ip):
    return f"security:block:ip:{ip}"


def get_violation_key(ip, scope):
    return f"security:violation:{scope}:ip:{ip}"


def is_ip_blocked(ip):
    if not ip:
        return False

    return bool(
        cache.get(
            get_block_key(ip)
        )
    )


def block_ip(
    ip,
    timeout=BLOCK_TIMEOUT,
):
    if not ip:
        return

    cache.set(
        get_block_key(ip),
        True,
        timeout=timeout,
    )


# ==================================================
# EMAIL
# ==================================================

def normalize_email(email):
    if not email:
        return None

    return email.strip().lower()


def get_email_hash(email):
    email = normalize_email(email)

    if not email:
        return None

    return hashlib.sha256(
        email.encode("utf-8")
    ).hexdigest()


def get_email_block_key(email):
    email_hash = get_email_hash(email)

    if not email_hash:
        return None

    return (
        f"security:block:"
        f"email:{email_hash}"
    )


def get_email_violation_key(
    email,
    scope,
):
    email_hash = get_email_hash(email)

    if not email_hash:
        return None

    return (
        f"security:violation:"
        f"{scope}:email:{email_hash}"
    )


def is_email_blocked(email):
    key = get_email_block_key(email)

    if not key:
        return False

    return bool(
        cache.get(key)
    )


def block_email(
    email,
    timeout=BLOCK_TIMEOUT,
):
    key = get_email_block_key(email)

    if not key:
        return

    cache.set(
        key,
        True,
        timeout=timeout,
    )


# ==================================================
# VIOLATION
# ==================================================

def increment_violation(key):
    count = cache.get(
        key,
        0,
    )

    count += 1

    cache.set(
        key,
        count,
        timeout=VIOLATION_TIMEOUT,
    )

    return count


# ==================================================
# THRESHOLDS
# ==================================================

def get_ip_block_threshold(scope):
    return IP_BLOCK_THRESHOLDS.get(
        scope,
        IP_BLOCK_THRESHOLDS["unknown"],
    )


def get_email_block_threshold(scope):
    return EMAIL_BLOCK_THRESHOLDS.get(
        scope
    )


# ==================================================
# IP VIOLATION
# ==================================================

def register_ip_throttle_violation(
    *,
    ip,
    scope,
):
    key = get_violation_key(
        ip,
        scope,
    )

    count = increment_violation(
        key,
    )

    threshold = get_ip_block_threshold(
        scope
    )

    if count >= threshold:

        block_ip(ip)

        return True, count

    return False, count


# ==================================================
# EMAIL VIOLATION
# ==================================================

def register_email_throttle_violation(
    *,
    email,
    scope,
):
    """
    فقط برای scopeهای تعریف‌شده در
    EMAIL_BLOCK_SCOPES فعال است.
    """

    if not email:
        return False, 0

    if scope not in EMAIL_BLOCK_SCOPES:
        return False, 0

    key = get_email_violation_key(
        email,
        scope,
    )

    if not key:
        return False, 0

    count = increment_violation(
        key,
    )

    threshold = get_email_block_threshold(
        scope
    )

    if threshold is not None and count >= threshold:

        block_email(email)

        return True, count

    return False, count


# ==================================================
# REGISTER THROTTLE VIOLATION
# ==================================================

def register_throttle_violation(
    *,
    ip,
    scope,
    email=None,
):
    """
    ثبت تخلف برای IP و در صورت امکان Email.

    IP:
        بر اساس IP_BLOCK_THRESHOLDS

    Email:
        فقط برای EMAIL_BLOCK_SCOPES
        و بر اساس EMAIL_BLOCK_THRESHOLDS
    """

    # -----------------------------
    # IP
    # -----------------------------

    ip_blocked, ip_attempts = (
        register_ip_throttle_violation(
            ip=ip,
            scope=scope,
        )
    )

    # -----------------------------
    # Email
    # -----------------------------

    email = normalize_email(email)

    email_blocked, email_attempts = (
        register_email_throttle_violation(
            email=email,
            scope=scope,
        )
    )

    return {
        "ip_blocked": ip_blocked,
        "email_blocked": email_blocked,
        "ip_attempts": ip_attempts,
        "email_attempts": email_attempts,
    }
