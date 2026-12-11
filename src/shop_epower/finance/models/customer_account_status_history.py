from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.finance.models.customer_account import (
    CustomerAccount,
    CustomerAccountStatus,
)


class CustomerAccountStatusHistory(models.Model):
    account = models.ForeignKey(
        CustomerAccount,
        verbose_name=gettext_lazy("Customer account"),
        on_delete=models.PROTECT,
        related_name="status_history",
    )

    old_status = models.CharField(
        verbose_name=gettext_lazy("Old status"),
        max_length=20,
        choices=CustomerAccountStatus.choices,
    )

    new_status = models.CharField(
        verbose_name=gettext_lazy("New status"),
        max_length=20,
        choices=CustomerAccountStatus.choices,
    )

    reason = models.TextField(verbose_name=gettext_lazy("Reason"))

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=gettext_lazy("Changed by"),
        on_delete=models.PROTECT,
        related_name="customer_account_status_changes",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Customer account status history")
        verbose_name_plural = gettext_lazy("Customer account status histories")
        indexes = [
            models.Index(
                fields=("account", "created_at"),
                name="fin_status_acct_created_idx",
            ),
        ]
