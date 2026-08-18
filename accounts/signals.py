from django.contrib.auth import (
    get_user_model,

)

from django.db.models.signals import (
    post_save,
)

from django.dispatch import (
    receiver,
)

from .models.profiles import (
    Profile,
)


User = get_user_model()

# =========================================================
# Create Profile
# =========================================================


@receiver(
    post_save,
    sender=User,
)
def save_profile(
    sender,
    instance,
    created,
    **kwargs,
):

    if created:

        Profile.objects.create(
            user=instance,
        )
