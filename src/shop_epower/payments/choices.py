from django.db import models
from django.utils.translation import gettext_lazy


class PaymentMethod(models.TextChoices):
    ON_RECEIPT = "on_receipt", gettext_lazy("On receipt")
    INVOICE = "invoice", gettext_lazy("By invoice")
    ONLINE = "online", gettext_lazy("Online payment")