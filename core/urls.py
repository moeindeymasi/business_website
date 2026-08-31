"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import CustomLoginView, CustomRegisterView

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'),
         name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    path(
        "ckeditor5/",
        include("django_ckeditor_5.urls")
    ),

    # ===========================
    # Custom Auth Views
    # ===========================

    path(
        "api/auth/",
        include("accounts.auth_urls")
    ),


    # ===========================
    # Remaining dj-rest-auth URLs
    # ===========================

    # path(
    #     'api/auth/',
    #     include('dj_rest_auth.urls')
    # ),

    # path(
    #     'api/auth/registration/',
    #     include('dj_rest_auth.registration.urls')
    # ),

    path('api/accounts/', include('accounts.urls')),
    path('api/blog/', include('blog.urls')),
    path('api/cms/', include('cms.urls')),
    path('api/communication/', include('communication.urls')),
    path('api/gallery/', include('gallery.urls')),
    path('api/products/', include('products.urls')),
    path('api/search/', include('search.urls')),
    path('api/services/', include('services.urls')),
    path('api/cart/', include('cart.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/payment/', include('payment.urls')),
]

# serving static and media for development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
