from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.payments.models.customer_payout import CustomerPayout


class CustomerPayoutSource(models.Model):
    payout = models.ForeignKey(
        CustomerPayout,
        verbose_name=gettext_lazy("Payout"),
        on_delete=models.PROTECT,
        related_name="sources",
    )

    deposit_transaction = models.ForeignKey(
        "finance.AccountTransaction",
        verbose_name=gettext_lazy("Deposit transaction"),
        on_delete=models.PROTECT,
        related_name="customer_payout_sources",
    )

    amount = models.DecimalField(
        verbose_name=gettext_lazy("Amount"),
        max_digits=18,
        decimal_places=2,
    )

    class Meta:
        verbose_name = gettext_lazy("Customer payout source")
        verbose_name_plural = gettext_lazy("Customer payout sources")
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "payout",
                    "deposit_transaction",
                ],
                name="customer_payout_source_unique_deposit",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    amount__gt=Decimal("0.00"),
                ),
                name="customer_payout_source_amount_positive",
            ),
        ]
