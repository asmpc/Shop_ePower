from django.conf import settings
from django.db import models
from django.utils.translation import gettext, gettext_lazy

from shop_epower.payments.models.payment import (
    Payment,
    PaymentStatus,
    get_payment_status_label,
)


class PaymentHistory(models.Model):
    payment = models.ForeignKey(
        Payment,
        verbose_name=gettext_lazy("Payment"),
        on_delete=models.CASCADE,
        related_name="history",
    )

    old_status = models.CharField(
        verbose_name=gettext_lazy("Old status"),
        max_length=30,
        choices=PaymentStatus.choices,
    )

    new_status = models.CharField(
        verbose_name=gettext_lazy("New status"),
        max_length=30,
        choices=PaymentStatus.choices,
    )

    comment = models.TextField(
        verbose_name=gettext_lazy("Comment"),
        blank=True,
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=gettext_lazy("Changed by"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        verbose_name=gettext_lazy("Created at"),
        auto_now_add=True,
    )

    class Meta:
        verbose_name = gettext_lazy("Payment history")
        verbose_name_plural = gettext_lazy("Payment histories")
        ordering = ["-created_at"]

    def get_old_status_display(self):
        return get_payment_status_label(self.old_status)

    def get_new_status_display(self):
        return get_payment_status_label(self.new_status)

    def __str__(self):
        return gettext(
            "Payment #%(payment_id)s: %(old_status)s -> %(new_status)s"
        ) % {
            "payment_id": self.payment_id,
            "old_status": self.get_old_status_display(),
            "new_status": self.get_new_status_display(),
        }
