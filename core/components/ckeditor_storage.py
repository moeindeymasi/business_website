from pathlib import Path
from uuid import uuid4
from urllib.parse import urljoin

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils import timezone


class CKEditorStorage(
    FileSystemStorage,
):
    """
    Storage مخصوص فایل‌های آپلودشده
    توسط CKEditor 5.
    """

    location = (
        settings.MEDIA_ROOT
        / "ckeditor"
        / "images"
    )

    base_url = urljoin(
        settings.MEDIA_URL,
        "ckeditor/images/",
    )

    def get_available_name(
        self,
        name,
        max_length=None,
    ):

        extension = (
            Path(name)
            .suffix
            .lower()
        )

        filename = (
            f"{uuid4().hex}"
            f"{extension}"
        )

        date_path = (
            timezone.now()
            .strftime("%Y/%m")
        )

        return (
            f"{date_path}/"
            f"{filename}"
        )
