from django.urls import (
    path,
)

from . import (
    views,
)

urlpatterns = [
    # دیدن لیست پست ها
    path(
        "posts/",
        views.PostListAPIView.as_view(),
        name="post-list",
    ),
    # دیدن جزییات پست و کامنت های آن
    path(
        "posts/<str:slug>/",
        views.PostDetailAPIView.as_view(),
        name="post-detail",
    ),
    # دیدن کامنت های پست
    path(
        "posts/<str:slug>/comments/",
        views.PostCommentListAPIView.as_view(),
        name="post-comment-list",
    ),
    # ایجاد کامنت
    path(
        "posts/<str:slug>/comments/",
        views.CommentCreateAPIView.as_view(),
        name="comment-create",
    ),
]
