import uuid

from django.db import models
from django.utils.translation import gettext_lazy


class BaseModel(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=gettext_lazy('Created at'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=gettext_lazy('Updated at'),
    )

    class Meta:
        abstract = True