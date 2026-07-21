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
