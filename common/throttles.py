# from rest_framework.throttling import AnonRateThrottle


# class LoginThrottle(AnonRateThrottle):
#     scope = "login"


# class RegisterThrottle(AnonRateThrottle):
#     scope = "register"

from rest_framework.throttling import ScopedRateThrottle


class CustomScopedRateThrottle(ScopedRateThrottle):
    """
    Base throttle.
    فقط throttle_scope داخل View تعیین می‌شود.
    """
    pass
