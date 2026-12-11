from django.conf import settings
from django.db import models
from django.utils.translation import gettext, gettext_lazy

from shop_epower.orders.models import Order
from shop_epower.payments.models.payment import Payment


class InvoiceStatus(models.TextChoices):
    ISSUED = "issued", gettext_lazy("Issued")
    CANCELLED = "cancelled", gettext_lazy("Cancelled")

class Invoice(models.Model):
    order = models.ForeignKey(
        Order,
        verbose_name=gettext_lazy("Order"),
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    payment = models.OneToOneField(
        Payment,
        verbose_name=gettext_lazy("Payment"),
        on_delete=models.PROTECT,
        related_name="invoice",
        null=True,
        blank=True,
    )

    invoice_number = models.CharField(
        verbose_name=gettext_lazy("Invoice number"),
        max_length=50,
        unique=True,
    )

    status = models.CharField(
        verbose_name=gettext_lazy("Status"),
        max_length=30,
        choices=InvoiceStatus.choices,
        default=InvoiceStatus.ISSUED,
    )

    # Seller snapshot

    seller_company_name = models.CharField(
        verbose_name=gettext_lazy("Seller company name"),
        max_length=255,
    )

    seller_short_company_name = models.CharField(
        verbose_name=gettext_lazy("Seller short company name"),
        max_length=255,
        blank=True,
    )

    seller_tax_id = models.CharField(
        verbose_name=gettext_lazy("Seller tax ID"),
        max_length=100,
    )

    seller_tax_registration_reason_code = models.CharField(
        verbose_name=gettext_lazy("Seller tax registration reason code"),
        max_length=100,
        blank=True,
    )

    seller_state_registration_number = models.CharField(
        verbose_name=gettext_lazy("Seller state registration number"),
        max_length=100,
        blank=True,
    )

    seller_legal_address = models.TextField(verbose_name=gettext_lazy("Seller legal address"))

    seller_actual_address = models.TextField(
        verbose_name=gettext_lazy("Seller actual address"),
        blank=True,
    )

    seller_bank_name = models.CharField(
        verbose_name=gettext_lazy("Seller bank name"),
        max_length=255,
    )

    seller_bank_account = models.CharField(
        verbose_name=gettext_lazy("Seller bank account"),
        max_length=255,
    )

    seller_bank_code = models.CharField(
        verbose_name=gettext_lazy("Seller bank code"),
        max_length=100,
        blank=True,
    )

    seller_correspondent_account = models.CharField(
        verbose_name=gettext_lazy("Seller correspondent account"),
        max_length=255,
        blank=True,
    )

    seller_phone = models.CharField(
        verbose_name=gettext_lazy("Seller phone"),
        max_length=100,
        blank=True,
    )

    seller_email = models.EmailField(
        verbose_name=gettext_lazy("Seller email"),
        blank=True,
    )

    # Buyer snapshot

    buyer_name = models.CharField(
        verbose_name=gettext_lazy("Buyer name"),
        max_length=255,
        blank=True,
    )

    buyer_email = models.EmailField(
        verbose_name=gettext_lazy("Buyer email"),
        blank=True,
    )

    buyer_phone = models.CharField(
        verbose_name=gettext_lazy("Buyer phone"),
        max_length=100,
        blank=True,
    )

    buyer_address = models.TextField(
        verbose_name=gettext_lazy("Buyer address"),
        blank=True,
    )

    buyer_is_legal_entity = models.BooleanField(
        verbose_name=gettext_lazy("Buyer is legal entity"),
        default=False,
    )

    buyer_company_name = models.CharField(
        verbose_name=gettext_lazy("Buyer company name"),
        max_length=255,
        blank=True,
    )

    buyer_tax_id = models.CharField(
        verbose_name=gettext_lazy("Buyer tax ID"),
        max_length=100,
        blank=True,
    )

    buyer_legal_address = models.TextField(
        verbose_name=gettext_lazy("Buyer legal address"),
        blank=True,
    )

    buyer_bank_name = models.CharField(
        verbose_name=gettext_lazy("Buyer bank name"),
        max_length=255,
        blank=True,
    )

    buyer_bank_account = models.CharField(
        verbose_name=gettext_lazy("Buyer bank account"),
        max_length=255,
        blank=True,
    )

    amount = models.DecimalField(
        verbose_name=gettext_lazy("Amount"),
        max_digits=12,
        decimal_places=2,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
    )

    cancel_comment = models.TextField(
        verbose_name=gettext_lazy("Cancellation comment"),
        blank=True,
    )

    cancelled_at = models.DateTimeField(
        verbose_name=gettext_lazy("Cancelled at"),
        null=True,
        blank=True,
    )

    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=gettext_lazy("Cancelled by"),
        on_delete=models.SET_NULL,
        null=True,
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
        verbose_name = gettext_lazy("Invoice")
        verbose_name_plural = gettext_lazy("Invoices")
        ordering = [
            "-created_at",
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(
                    status=InvoiceStatus.ISSUED,
                ),
                name="invoice_one_issued_per_order",
            ),
        ]

    def __str__(self):
        return gettext(
            "Invoice %(invoice_number)s for Order #%(order_id)s"
        ) % {
            "invoice_number": self.invoice_number,
            "order_id": self.order_id,
        }
