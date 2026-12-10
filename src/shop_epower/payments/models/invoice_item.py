from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.payments.models.invoice import Invoice


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        verbose_name=gettext_lazy("Invoice"),
        on_delete=models.PROTECT,
        related_name="items",
    )

    product_name = models.CharField(
        verbose_name=gettext_lazy("Product name"),
        max_length=255,
    )

    unit_price = models.DecimalField(
        verbose_name=gettext_lazy("Unit price"),
        max_digits=10,
        decimal_places=2,
    )

    quantity = models.PositiveIntegerField(verbose_name=gettext_lazy("Quantity"))

    total_price = models.DecimalField(
        verbose_name=gettext_lazy("Total price"),
        max_digits=12,
        decimal_places=2,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
    )

    class Meta:
        verbose_name = gettext_lazy("Invoice item")
        verbose_name_plural = gettext_lazy("Invoice items")
        ordering = ["pk"]
