from .. import (
    custom_exceptions,
)


class ProfileService:

    REQUIRED_ADDRESS_FIELDS = (
        "province",
        "city",
        "address",
        "postal_code",
    )

    @classmethod
    def validate_address(
        cls,
        profile,
    ):

        is_complete = all(
            getattr(profile, field)
            for field in cls.REQUIRED_ADDRESS_FIELDS
        )

        if not is_complete:
            raise custom_exceptions.IncompleteProfileAddressException()

        return True
