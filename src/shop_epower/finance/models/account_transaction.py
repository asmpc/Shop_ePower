from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.finance.models.customer_account import CustomerAccount


class AccountTransactionType(models.TextChoices):
    DEPOSIT = "deposit", gettext_lazy("Deposit")
    DEBT_INCREASE = "debt_increase", gettext_lazy("Debt increase")
    ALLOCATION = "allocation", gettext_lazy("Allocation")
    FUNDS_ASSIGNMENT = "funds_assignment", gettext_lazy("Funds assignment")
    FUNDS_APPLICATION = "funds_application", gettext_lazy("Funds application")
    REFUND = "refund", gettext_lazy("Refund")
    PAYOUT = "payout", gettext_lazy("Payout")
    REVERSAL = "reversal", gettext_lazy("Reversal")


class AccountTransactionActorType(models.TextChoices):
    CUSTOMER = "customer", gettext_lazy("Customer")
    MANAGER = "manager", gettext_lazy("Manager")
    ADMIN = "admin", gettext_lazy("Admin")
    SYSTEM = "system", gettext_lazy("System")


class AccountTransaction(models.Model):
    account = models.ForeignKey(
        CustomerAccount,
        verbose_name=gettext_lazy("Customer account"),
        on_delete=models.PROTECT,
        related_name="transactions",
    )

    operation_type = models.CharField(
        verbose_name=gettext_lazy("Operation type"),
        max_length=30,
        choices=AccountTransactionType.choices,
    )

    available_delta = models.DecimalField(
        verbose_name=gettext_lazy("Available delta"),
        max_digits=18,
        decimal_places=2,
    )

    debt_delta = models.DecimalField(
        verbose_name=gettext_lazy("Debt delta"),
        max_digits=18,
        decimal_places=2,
    )

    available_balance_after = models.DecimalField(
        verbose_name=gettext_lazy("Available balance after"),
        max_digits=18,
        decimal_places=2,
    )

    debt_balance_after = models.DecimalField(
        verbose_name=gettext_lazy("Debt balance after"),
        max_digits=18,
        decimal_places=2,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
    )

    operation_key = models.CharField(
        verbose_name=gettext_lazy("Operation key"),
        max_length=255,
        unique=True,
    )

    reversal_of = models.OneToOneField(
        "self",
        verbose_name=gettext_lazy("Reversal of"),
        on_delete=models.PROTECT,
        related_name="reversal",
        null=True,
        blank=True,
    )

    comment = models.TextField(
        verbose_name=gettext_lazy("Comment"),
        blank=True,
    )

    actor_type = models.CharField(
        verbose_name=gettext_lazy("Actor type"),
        max_length=20,
        choices=AccountTransactionActorType.choices,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=gettext_lazy("Created by"),
        on_delete=models.PROTECT,
        related_name="created_account_transactions",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Account transaction")
        verbose_name_plural = gettext_lazy("Account transactions")
        indexes = [
            models.Index(
                fields=("account", "created_at"),
                name="fin_tx_account_created_idx",
            ),
            models.Index(
                fields=("operation_type",),
                name="fin_tx_operation_type_idx",
            ),
            models.Index(
                fields=("actor_type",),
                name="fin_tx_actor_type_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    available_balance_after__gte=Decimal("0.00"),
                ),
                name=("account_transaction_available_balance_after_nonnegative"),
            ),
            models.CheckConstraint(
                condition=models.Q(
                    debt_balance_after__gte=Decimal("0.00"),
                ),
                name=("account_transaction_debt_balance_after_nonnegative"),
            ),
            models.CheckConstraint(
                condition=~models.Q(
                    available_delta=Decimal("0.00"),
                    debt_delta=Decimal("0.00"),
                ),
                name="account_transaction_nonzero_delta",
            ),
        ]
