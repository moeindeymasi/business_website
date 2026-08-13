from pathlib import (
    Path,
)

from uuid import (
    uuid4,
)


def profile_image_upload_path(
    instance,
    filename,
):
    extension = Path(filename).suffix.lower()

    filename = (
        f"{uuid4().hex}"
        f"{extension}"
    )

    return (
        "accounts/avatars/"
        f"{instance.created_date:%Y/%m}/"
        f"{filename}"
    )
