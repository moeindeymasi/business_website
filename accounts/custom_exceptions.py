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
            "لطفاً اطلاعات آدرس خود را "
            "در پروفایل کامل کنید."
        ),
        "action": {
            "label": "تکمیل پروفایل",
            "url": "/api/accounts/profile/",
        },
    }
