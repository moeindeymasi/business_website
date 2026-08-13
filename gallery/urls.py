from django.urls import (
    path,
)

from . import (
    views,
)

urlpatterns = [
    # دیدن لیست عکس های گالری
    path(
        "",
        views.GalleryImageListAPIView.as_view(),
        name="gallery-list",
    ),
]
