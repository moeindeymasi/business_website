from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.GalleryImageListAPIView.as_view(),
        name="gallery-list",
    ),
]
