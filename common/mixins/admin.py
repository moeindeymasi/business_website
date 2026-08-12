from django.contrib import admin
from common.utils.date import to_jalali


class JalaliDateAdminMixin:
    """
    Mixin برای نمایش تاریخ‌های created_date و updated_date
    به صورت جلالی در Django Admin.
    """

    @admin.display(
        description="تاریخ ایجاد",
        ordering="created_date",
    )
    def jalali_created_date(self, obj):
        if not obj or not obj.created_date:
            return "-"

        return to_jalali(
            obj.created_date,
            "%Y/%m/%d - %H:%M:%S",
        )

    @admin.display(
        description="آخرین بروزرسانی",
        ordering="updated_date",
    )
    def jalali_updated_date(self, obj):
        if not obj or not obj.updated_date:
            return "-"

        return to_jalali(
            obj.updated_date,
            "%Y/%m/%d - %H:%M:%S",
        )
