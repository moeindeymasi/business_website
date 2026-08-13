from pathlib import (
    Path,
)

from uuid import (
    uuid4,
)


def post_image_upload_path(
    instance,
    filename,
):
    extension = Path(filename).suffix.lower()

    filename = (
        f"{uuid4().hex}"
        f"{extension}"
    )

    return (
        "blog/covers/"
        f"{instance.created_date:%Y/%m}/"
        f"{filename}"
    )
