from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy


class PayoutMethod(models.TextChoices):
    CASH = "cash", gettext_lazy("Cash")
    BANK_TRANSFER = "bank_transfer", gettext_lazy("Bank transfer")


class CustomerPayout(models.Model):
    account_transaction = models.OneToOneField(
        "finance.AccountTransaction",
        verbose_name=gettext_lazy("Account transaction"),
        on_delete=models.PROTECT,
        related_name="customer_payout",
    )

    amount = models.DecimalField(
        verbose_name=gettext_lazy("Amount"),
        max_digits=18,
        decimal_places=2,
    )

    method = models.CharField(
        verbose_name=gettext_lazy("Method"),
        max_length=30,
        choices=PayoutMethod.choices,
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Customer payout")
        verbose_name_plural = gettext_lazy("Customer payouts")
        ordering = [
            "-created_at",
            "-pk",
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    amount__gt=Decimal("0.00"),
                ),
                name="customer_payout_amount_positive",
            ),
        ]
