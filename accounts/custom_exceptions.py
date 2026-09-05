from rest_framework import (
    status,
)

from rest_framework.exceptions import (
    APIException,
)


class BadRequestAPIException(
    APIException,
):

    status_code = status.HTTP_400_BAD_REQUEST


class IncompleteProfileAddressException(
    BadRequestAPIException,
):

    default_code = (
        "incomplete_profile_address"
    )

    default_detail = {
        "message": (
            "اطلاعات آدرس در پروفایل کامل نیست."
        ),
        "action": {
            "label": "تکمیل پروفایل",
            "url": "/api/accounts/profile/",
        },
    }


class PhoneOTPDisabledException(
    BadRequestAPIException,
):

    default_code = (
        "phone_otp_disabled"
    )

    default_detail = (
        "تأیید شماره موبایل در حال حاضر "
        "فعال نیست."
    )
