# ===================================
# Rest Framework Settings
# ===================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {

        # عمومی
        "anon": "100/min",
        "user": "1000/day",

        # Auth
        "login": "5/min",
        "register": "3/min",
        "send_otp": "5/min",
        "password_reset": "5/hour",
        "password_change": "10/hour",
        "verify_email": "10/hour",
        "resend_verify_email": "5/hour",

        "token_refresh": "60/min",
        "token_verify": "120/min",

        # Profile
        "profile_update": "20/hour",

        # Ticket
        "ticket_create": "10/hour",
        "ticket_reply": "30/min",

        # Contact
        "contact_message": "5/hour",

        # Admin
        "admin_action": "100/min",
    },
    # pagination
    "DEFAULT_PAGINATION_CLASS":
        "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
    # custom exception handler
    "EXCEPTION_HANDLER":
        "common.exceptions.custom_exception_handler",
}
