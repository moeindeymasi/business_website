from django.conf import settings
from django.contrib.contenttypes.models import (
    ContentType,
)
from django.contrib.contenttypes.fields import (
    GenericForeignKey,
)
from django.db import models


class BaseModel(models.Model):

    class Meta:
        abstract = True


class TimeStampedModel(BaseModel):
    created_date = models.DateTimeField(
        verbose_name="تاریخ ایجاد", auto_now_add=True)
    updated_date = models.DateTimeField(
        verbose_name="تاریخ بروزرسانی", auto_now=True)

    class Meta:
        abstract = True


class UserReaction(
    TimeStampedModel,
):

    LIKE = "like"
    DISLIKE = "dislike"

    REACTION_CHOICES = [
        (
            LIKE,
            "لایک",
        ),
        (
            DISLIKE,
            "دیسلایک",
        ),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reactions",
    )

    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
    )

    object_id = models.PositiveIntegerField()

    content_object = GenericForeignKey(
        "content_type",
        "object_id",
    )

    reaction = models.CharField(
        max_length=10,
        choices=REACTION_CHOICES,
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "user",
                    "content_type",
                    "object_id",
                ],
                name=(
                    "unique_user_reaction"
                ),
            ),
        ]
