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
# USERNAME BLOCK
# فقط برای scopeهای واقعاً username محور
# ==================================================

USERNAME_BLOCK_SCOPES = {
    "login",
    "password_reset",
}


USERNAME_BLOCK_THRESHOLDS = {
    "login": 15,
    "password_reset": 10,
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
# USERNAME
# ==================================================

def normalize_username(username):
    if not username:
        return None

    return username.strip().lower()


def get_username_hash(username):
    username = normalize_username(username)

    if not username:
        return None

    return hashlib.sha256(
        username.encode("utf-8")
    ).hexdigest()


def get_username_block_key(username):
    username_hash = get_username_hash(username)

    if not username_hash:
        return None

    return (
        f"security:block:"
        f"username:{username_hash}"
    )


def get_username_violation_key(
    username,
    scope,
):
    username_hash = get_username_hash(username)

    if not username_hash:
        return None

    return (
        f"security:violation:"
        f"{scope}:username:{username_hash}"
    )


def is_username_blocked(username):
    key = get_username_block_key(username)

    if not key:
        return False

    return bool(
        cache.get(key)
    )


def block_username(
    username,
    timeout=BLOCK_TIMEOUT,
):
    key = get_username_block_key(username)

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


def get_username_block_threshold(scope):
    return USERNAME_BLOCK_THRESHOLDS.get(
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
# USERNAME VIOLATION
# ==================================================

def register_username_throttle_violation(
    *,
    username,
    scope,
):
    """
    فقط برای scopeهای تعریف‌شده در
    USERNAME_BLOCK_SCOPES فعال است.
    """

    if not username:
        return False, 0

    if scope not in USERNAME_BLOCK_SCOPES:
        return False, 0

    key = get_username_violation_key(
        username,
        scope,
    )

    if not key:
        return False, 0

    count = increment_violation(
        key,
    )

    threshold = get_username_block_threshold(
        scope
    )

    if threshold is not None and count >= threshold:

        block_username(username)

        return True, count

    return False, count


# ==================================================
# REGISTER THROTTLE VIOLATION
# ==================================================

def register_throttle_violation(
    *,
    ip,
    scope,
    username=None,
):
    """
    ثبت تخلف برای IP و در صورت امکان USERNAME.

    IP:
        بر اساس IP_BLOCK_THRESHOLDS

    USERNAME:
        فقط برای USERNAME_BLOCK_SCOPES
        و بر اساس USERNAME_BLOCK_THRESHOLDS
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
    # Username
    # -----------------------------

    username = normalize_username(username)

    username_blocked, username_attempts = (
        register_username_throttle_violation(
            username=username,
            scope=scope,
        )
    )

    return {
        "ip_blocked": ip_blocked,
        "username_blocked": username_blocked,
        "ip_attempts": ip_attempts,
        "username_attempts": username_attempts,
    }
