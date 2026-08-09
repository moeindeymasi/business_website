from datetime import date, datetime

import jdatetime
from django.utils import timezone


def to_jalali(
    value,
    format_str: str = "%Y-%m-%d %H:%M:%S",
) -> str:
    """
    تبدیل تاریخ/زمان میلادی به تاریخ/زمان جلالی.

    ورودی‌های قابل قبول:
        - datetime
        - date
        - string با فرمت:
            YYYY-MM-DD HH:MM:SS
            YYYY-MM-DD

    datetimeهای timezone-aware با timezone پروژه
    (TIME_ZONE) به زمان محلی تبدیل می‌شوند.

    مثال:

        to_jalali(datetime_object)

        to_jalali(
            datetime_object,
            "%Y/%m/%d - %H:%M"
        )

        to_jalali("2026-08-09 18:30:00")

    خروجی:
        رشته جلالی
    """

    # --------------------------------------------------------
    # String
    # --------------------------------------------------------

    if isinstance(value, str):
        value = value.strip()

        if not value:
            raise ValueError("تاریخ نمی‌تواند خالی باشد.")

        parsed_value = None

        # YYYY-MM-DD HH:MM:SS
        try:
            parsed_value = datetime.strptime(
                value,
                "%Y-%m-%d %H:%M:%S",
            )
        except ValueError:
            pass

        # YYYY-MM-DD
        if parsed_value is None:
            try:
                parsed_value = datetime.strptime(
                    value,
                    "%Y-%m-%d",
                )
            except ValueError:
                pass

        if parsed_value is None:
            raise ValueError(
                "فرمت تاریخ نامعتبر است. "
                "فرمت‌های قابل قبول: "
                "YYYY-MM-DD HH:MM:SS یا YYYY-MM-DD"
            )

        value = parsed_value

    # --------------------------------------------------------
    # datetime
    # --------------------------------------------------------

    if isinstance(value, datetime):

        # اگر datetime timezone-aware باشد،
        # آن را به timezone پروژه تبدیل می‌کنیم.
        if timezone.is_aware(value):
            value = timezone.localtime(value)

        # اگر naive باشد، آن را متعلق به timezone پروژه
        # در نظر می‌گیریم.
        else:
            value = timezone.make_aware(
                value,
                timezone.get_current_timezone(),
            )

        jalali_value = jdatetime.datetime.fromgregorian(
            datetime=value,
        )

        return jalali_value.strftime(format_str)

    # --------------------------------------------------------
    # date
    # --------------------------------------------------------

    if isinstance(value, date):

        jalali_value = jdatetime.date.fromgregorian(
            date=value,
        )

        return jalali_value.strftime(format_str.split(" ")[0])

    # --------------------------------------------------------
    # Invalid type
    # --------------------------------------------------------

    raise TypeError(
        "ورودی باید از نوع datetime، date یا string باشد."
    )
