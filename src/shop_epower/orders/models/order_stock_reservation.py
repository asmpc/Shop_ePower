from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.orders.models.order_item import OrderItem


class OrderStockReservation(models.Model):
    order_item = models.ForeignKey(
        OrderItem,
        verbose_name=gettext_lazy("Order item"),
        on_delete=models.CASCADE,
        related_name="stock_reservations",
    )

    supplier_product = models.ForeignKey(
        "suppliers.SupplierProduct",
        verbose_name=gettext_lazy("Supplier product"),
        on_delete=models.PROTECT,
        related_name="order_stock_reservations",
    )

    quantity = models.PositiveIntegerField(
        verbose_name=gettext_lazy("Quantity"),
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Order stock reservation")
        verbose_name_plural = gettext_lazy("Order stock reservations")
        ordering = ["id"]

    def __str__(self):
        return (
            f"{self.order_item.product_name} "
            f"x {self.quantity}"
        )
