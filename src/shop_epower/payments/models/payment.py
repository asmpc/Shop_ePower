from django.db import models
from django.utils.crypto import get_random_string
from django.utils.translation import gettext, gettext_lazy

from shop_epower.core.currency import get_base_currency
from shop_epower.orders.models import Order
from shop_epower.payments.choices import PaymentMethod


class PaymentStatus(models.TextChoices):
    PAID = "paid", gettext_lazy("Paid")
    CANCELLED = "cancelled", gettext_lazy("Cancelled")


class PaymentProvider(models.TextChoices):
    MANUAL = "manual", gettext_lazy("Manual")


def get_payment_status_label(value):
    """Display current and archived values without changing accepted choices."""
    labels = dict(PaymentStatus.choices)
    labels.update({
        "pending": gettext("Pending"),
        "failed": gettext("Failed"),
    })
    return labels.get(value, value)


class Payment(models.Model):
    order = models.ForeignKey(
        Order,
        verbose_name=gettext_lazy("Order"),
        on_delete=models.PROTECT,
        related_name="payments",
        null=True,
        blank=True,
    )

    deposit_transaction = models.OneToOneField(
        "finance.AccountTransaction",
        verbose_name=gettext_lazy("Deposit transaction"),
        on_delete=models.PROTECT,
        related_name="payment_receipt",
        null=True,
        blank=True,
    )

    method = models.CharField(
        verbose_name=gettext_lazy("Method"),
        max_length=30,
        choices=PaymentMethod.choices,
    )

    status = models.CharField(
        verbose_name=gettext_lazy("Status"),
        max_length=30,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PAID,
    )

    provider = models.CharField(
        verbose_name=gettext_lazy("Provider"),
        max_length=30,
        choices=PaymentProvider.choices,
        default=PaymentProvider.MANUAL,
    )

    amount = models.DecimalField(
        verbose_name=gettext_lazy("Amount"),
        max_digits=12,
        decimal_places=2,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
        default=get_base_currency,
    )

    transaction_id = models.CharField(
        verbose_name=gettext_lazy("Transaction ID"),
        max_length=100,
        unique=True,
        blank=True,
    )

    provider_payment_id = models.CharField(
        verbose_name=gettext_lazy("Provider payment ID"),
        max_length=255,
        blank=True,
    )

    manager_comment = models.TextField(
        verbose_name=gettext_lazy("Manager comment"),
        blank=True,
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        verbose_name=gettext_lazy("Updated at"),
        auto_now=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Payment")
        verbose_name_plural = gettext_lazy("Payments")
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(order__isnull=False)
                    | models.Q(deposit_transaction__isnull=False)
                ),
                name="payment_requires_order_or_deposit",
            ),
        ]

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = get_random_string(32)

        super().save(*args, **kwargs)

    def get_status_display(self):
        return get_payment_status_label(self.status)

    def get_provider_display(self):
        if self.provider == "mock":
            return gettext("Mock provider (archive)")
        return dict(PaymentProvider.choices).get(self.provider, self.provider)

    def __str__(self):
        return gettext(
            "Payment #%(payment_id)s for Order #%(order_id)s (%(status)s)"
        ) % {
            "payment_id": self.pk,
            "order_id": self.order_id,
            "status": self.get_status_display(),
        }
