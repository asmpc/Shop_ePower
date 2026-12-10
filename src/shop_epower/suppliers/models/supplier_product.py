from django.db import models
from django.utils.translation import gettext, gettext_lazy

from shop_epower.catalog.models import Product
from shop_epower.suppliers.models.supplier import Supplier


class SupplierProduct(models.Model):

    CURRENCY_CHOICES = [
        ('BYN', 'BYN'),
        ('RUB', 'RUB'),
        ('USD', 'USD'),
    ]

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name="supplier_products",
        verbose_name=gettext_lazy('Supplier'),
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="supplier_products",
        verbose_name=gettext_lazy('Product'),
    )

    supplier_article = models.CharField(
        max_length=255,
        verbose_name=gettext_lazy('Supplier article'),
    )

    supplier_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=gettext_lazy('Supplier price'),
    )

    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='BYN',
        verbose_name=gettext_lazy('Currency'),
    )

    stock_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name=gettext_lazy('Stock quantity'),
    )

    lead_time_days = models.PositiveIntegerField(
        default=0,
        verbose_name=gettext_lazy('Lead time in days'),
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=gettext_lazy('Is active'),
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
        ordering = ["supplier", "product"]
        unique_together = (
            "supplier",
            "product",
            "supplier_article",
        )
        verbose_name = gettext_lazy('Supplier Product')
        verbose_name_plural = gettext_lazy('Supplier Products')


    def __str__(self):
        return gettext("%(product)s from %(supplier)s (%(currency)s)") % {
            "product": self.product.name,
            "supplier": self.supplier.name,
            "currency": self.currency,
        }
