from urllib.parse import urljoin

from django.conf import settings
from django.core.files.storage import FileSystemStorage


class CKEditorStorage(FileSystemStorage):
    """
    Storage مخصوص فایل‌های آپلودشده توسط CKEditor 5.

    فایل‌ها در:
        MEDIA_ROOT/ckeditor/

    ذخیره می‌شوند و URL آن‌ها از:
        MEDIA_URL/ckeditor/
    ساخته می‌شود.
    """

    location = settings.MEDIA_ROOT / "ckeditor"
    base_url = urljoin(settings.MEDIA_URL, "ckeditor/")
