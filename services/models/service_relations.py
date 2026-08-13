from django.contrib.auth import (
    get_user_model,
)

from django.db import (
    models,
)

from common.models import (
    TimeStampedModel,
)

from ..utils import (
    service_image_upload_path,
)

from ..models.services import (
    Service,
)

User = get_user_model()


# =========================================================
# Service Image
# =========================================================

class ServiceImage(
    TimeStampedModel,
):

    service = models.ForeignKey(
        Service,
        verbose_name="سرویس",
        on_delete=models.CASCADE,
        related_name="images",
    )

    image = models.ImageField(
        verbose_name="عکس",
        upload_to=service_image_upload_path,
    )

    alt = models.CharField(
        verbose_name="متن جایگزین عکس",
        max_length=255,
        blank=True,
        help_text=(
            "برای سئو و دسترس‌پذیری، "
            "توضیح کوتاهی درباره تصویر وارد کنید."
        ),
    )

    is_primary = models.BooleanField(
        default=False,
        verbose_name="عکس اصلی",
    )

    class Meta:

        verbose_name = "عکس سرویس"

        verbose_name_plural = (
            "عکس های سرویس"
        )

    # =====================================================
    # Save
    # =====================================================

    def save(
        self,
        *args,
        **kwargs,
    ):

        self.full_clean()

        # -----------------------------------------------
        # فقط یک عکس اصلی برای هر سرویس
        # -----------------------------------------------

        if self.is_primary:

            (
                ServiceImage.objects
                .filter(
                    service=self.service,
                    is_primary=True,
                )
                .exclude(
                    pk=self.pk,
                )
                .update(
                    is_primary=False,
                )
            )

        # -----------------------------------------------
        # Default Alt
        # -----------------------------------------------

        if not self.alt:

            self.alt = (
                self.service.title
            )

        super().save(
            *args,
            **kwargs,
        )

    # =====================================================
    # String
    # =====================================================

    def __str__(self):

        return (
            f"عکس سرویس: "
            f"{self.service.title}"
        )
