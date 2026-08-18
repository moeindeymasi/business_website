from django.urls import (
    path,
)


from . import (
    views,
)


urlpatterns = [

    path(
        "",
        views.CartRetrieveAPIView.as_view(),
        name="cart-detail",
    ),


    path(
        "items/",
        views.CartItemCreateAPIView.as_view(),
        name="cart-item-create",
    ),


    path(
        "items/<int:pk>/",
        views.CartItemUpdateAPIView.as_view(),
        name="cart-item-update",
    ),


    path(
        "items/<int:pk>/delete/",
        views.CartItemDeleteAPIView.as_view(),
        name="cart-item-delete",
    ),

]
