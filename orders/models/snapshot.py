from django.contrib.auth import (
    get_user_model,

)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

from .shipping import (
    ShippingMethod,
)

from products.models.products import (
    Product,
)

User = get_user_model()

# =========================================================
# Customer Snapshot
# =========================================================


class CustomerSnapshot(
    TimeStampedModel,
):

    user = models.ForeignKey(
        User,
        verbose_name="کاربر",
        on_delete=models.PROTECT,
        related_name="customer_snapshots",
    )

    full_name = models.CharField(
        verbose_name="نام کامل",
        max_length=255,
    )

    phone = models.CharField(
        verbose_name="شماره تماس",
        max_length=20,
    )

    email = models.EmailField(
        verbose_name="ایمیل",
        blank=True,
        null=True,
    )

    class Meta:

        verbose_name = (
            "اسنپ شات مشتری"
        )

        verbose_name_plural = (
            "اسنپ شات های مشتری"
        )

    def __str__(
        self,
    ):

        return self.full_name

# =========================================================
# Address Snapshot
# =========================================================


class AddressSnapshot(
    TimeStampedModel,
):

    receiver_name = models.CharField(
        verbose_name="نام گیرنده",
        max_length=255,
    )

    phone = models.CharField(
        verbose_name="شماره تلفن",
        max_length=20,
    )

    province = models.CharField(
        verbose_name="استان",
        max_length=100,
    )

    city = models.CharField(
        verbose_name="شهر",
        max_length=100,
    )

    address = models.TextField(
        verbose_name="آدرس",
    )

    postal_code = models.CharField(
        verbose_name="کدپستی",
        max_length=20,
    )

    def __str__(
        self,
    ):

        return (
            f"{self.city} - "
            f"{self.receiver_name}"
        )


# =========================================================
# Shipping Method Snapshot
# =========================================================


class ShippingMethodSnapshot(
    TimeStampedModel,
):

    shipping_method = models.ForeignKey(
        ShippingMethod,
        verbose_name="روش ارسال",
        on_delete=models.PROTECT,
        related_name="snapshots",
    )

    title = models.CharField(
        verbose_name="عنوان",
        max_length=200,
    )

    code = models.CharField(
        verbose_name="کد",
        max_length=100,
    )

    def __str__(
        self,
    ):

        return self.title


class ProductSnapshot(
    TimeStampedModel,
):

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.PROTECT,
        related_name="snapshots",
    )

    product_name = models.CharField(
        verbose_name="نام محصول",
        max_length=255,
    )

    variant_option_values = models.JSONField(
        verbose_name="مقادیر گزینه",
    )

    variant_sku = models.CharField(
        verbose_name="SKU",
        max_length=100,
    )

    def __str__(
        self,
    ):

        return self.product_name
