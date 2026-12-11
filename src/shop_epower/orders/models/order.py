from django.conf import settings
from django.db import models
from django.utils.translation import gettext, gettext_lazy

from shop_epower.core.currency import get_base_currency
from shop_epower.payments.choices import PaymentMethod


class OrderStatus(models.TextChoices):
    NEW = "new", gettext_lazy("New")
    PROCESSING = "processing", gettext_lazy("Processing")
    PAID = "paid", gettext_lazy("Paid")
    SHIPPED = "shipped", gettext_lazy("Shipped")
    COMPLETED = "completed", gettext_lazy("Completed")
    CANCELLED = "cancelled", gettext_lazy("Cancelled")


class OrderCancellationReason(models.TextChoices):
    CLIENT_REFUSED = "client_refused", gettext_lazy("Client refused")
    SUPPLIER_UNAVAILABLE = "supplier_unavailable", gettext_lazy("Supplier unavailable")
    DELIVERY_COST = "delivery_cost", gettext_lazy("Delivery cost")
    OTHER = "other", gettext_lazy("Other")


class DeliveryMethod(models.TextChoices):
    PICKUP = "pickup", gettext_lazy("Pickup")
    SHIPPING = "shipping", gettext_lazy("Shipping")


class DeliveryProvider(models.TextChoices):
    POST = "post", gettext_lazy("Post")
    TRANSPORT_COMPANY = (
        "transport_company",
        gettext_lazy("Transport company"),
    )
    OTHER = "other", gettext_lazy("Other")


class Order(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=gettext_lazy("User"),
        on_delete=models.PROTECT,
        related_name="orders",
    )

    customer_account = models.ForeignKey(
        "finance.CustomerAccount",
        verbose_name=gettext_lazy("Customer account"),
        on_delete=models.PROTECT,
        related_name="orders",
        null=True,
        blank=True,
    )

    status = models.CharField(
        verbose_name=gettext_lazy("Status"),
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.NEW,
    )

    payment_method = models.CharField(
        verbose_name=gettext_lazy("Payment method"),
        max_length=30,
        choices=PaymentMethod.choices,
        blank=True,
        default="",
    )

    cancellation_reason = models.CharField(
        verbose_name=gettext_lazy("Cancellation reason"),
        max_length=50,
        choices=OrderCancellationReason.choices,
        blank=True,
    )

    cancellation_comment = models.TextField(
        verbose_name=gettext_lazy("Cancellation comment"),
        blank=True,
    )

    delivery_method = models.CharField(
        verbose_name=gettext_lazy("Delivery method"),
        max_length=20,
        choices=DeliveryMethod.choices,
        default=DeliveryMethod.PICKUP,
    )

    delivery_provider = models.CharField(
        verbose_name=gettext_lazy("Delivery provider"),
        max_length=50,
        choices=DeliveryProvider.choices,
        blank=True,
    )

    delivery_address = models.TextField(
        verbose_name=gettext_lazy("Delivery address"),
        blank=True,
        null=True,
    )

    delivery_comment = models.TextField(
        verbose_name=gettext_lazy("Delivery comment"),
        blank=True,
    )

    order_comment = models.TextField(
        verbose_name=gettext_lazy("Order comment"),
        blank=True,
    )

    manager_delivery_comment = models.TextField(
        verbose_name=gettext_lazy("Manager delivery comment"),
        blank=True,
    )

    delivery_cost = models.DecimalField(
        verbose_name=gettext_lazy("Delivery cost"),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
    )

    delivery_paid_by_customer_on_receipt = models.BooleanField(
        verbose_name=gettext_lazy("Delivery paid by customer on receipt"),
        default=False,
    )

    is_legal_entity = models.BooleanField(
        verbose_name=gettext_lazy("Is legal entity"),
        default=False,
    )

    customer_name = models.CharField(
        verbose_name=gettext_lazy("Customer name"),
        max_length=255,
    )

    customer_email = models.EmailField(
        verbose_name=gettext_lazy("Customer email"),
    )

    customer_phone = models.CharField(
        verbose_name=gettext_lazy("Customer phone"),
        max_length=30,
        blank=True,
    )

    company_name = models.CharField(
        verbose_name=gettext_lazy("Company name"),
        max_length=255,
        blank=True,
    )

    tax_id = models.CharField(
        verbose_name=gettext_lazy("Tax ID"),
        max_length=50,
        blank=True,
    )

    legal_address = models.TextField(
        verbose_name=gettext_lazy("Legal address"),
        blank=True,
    )

    bank_name = models.CharField(
        verbose_name=gettext_lazy("Bank name"),
        max_length=255,
        blank=True,
    )

    bank_account = models.CharField(
        verbose_name=gettext_lazy("Bank account"),
        max_length=100,
        blank=True,
    )

    total_price = models.DecimalField(
        verbose_name=gettext_lazy("Total price"),
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    currency_snapshot = models.CharField(
        verbose_name=gettext_lazy("Currency snapshot"),
        max_length=10,
        default=get_base_currency,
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
        verbose_name = gettext_lazy("Order")
        verbose_name_plural = gettext_lazy("Orders")
        ordering = ["-created_at"]

    def __str__(self):
        return gettext("Order #%(order)s by %(email)s") % {
            "order": self.pk,
            "email": self.customer_email,
        }
