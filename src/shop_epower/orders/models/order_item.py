from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.core.currency import get_base_currency
from shop_epower.orders.models.order import Order


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        verbose_name=gettext_lazy("Order"),
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        "catalog.Product",
        verbose_name=gettext_lazy("Product"),
        on_delete=models.PROTECT,
        related_name="order_items",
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

    quantity = models.PositiveIntegerField(
        verbose_name=gettext_lazy("Quantity"),
    )

    total_price = models.DecimalField(
        verbose_name=gettext_lazy("Total price"),
        max_digits=12,
        decimal_places=2,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
        default=get_base_currency,
    )

    class Meta:
        verbose_name = gettext_lazy("Order item")
        verbose_name_plural = gettext_lazy("Order items")

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
