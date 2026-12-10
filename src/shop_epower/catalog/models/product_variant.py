from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.core.models import BaseModel


class ProductVariantGroup(BaseModel):
    """
    Groups several purchasable Products as variants of each other.

    IMPORTANT:
    Product is always a purchasable unit.
    Variants are only relationships between similar products
    such as color, size, version, etc.
    """

    name = models.CharField(
        max_length=255,
        verbose_name=gettext_lazy('Name'),
    )

    variant_type = models.CharField(
        max_length=50,
        default="color",
        verbose_name=gettext_lazy('Variant type'),
        help_text=gettext_lazy('For example: color, size, version, material.'),
    )

    products = models.ManyToManyField(
        "catalog.Product",
        related_name="variant_groups",
        verbose_name=gettext_lazy('Products'),
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=gettext_lazy('Is active'),
    )

    class Meta:
        verbose_name = gettext_lazy('Product variant group')
        verbose_name_plural = gettext_lazy('Product variant groups')

    def __str__(self):
        return f"{self.name} ({self.variant_type})"