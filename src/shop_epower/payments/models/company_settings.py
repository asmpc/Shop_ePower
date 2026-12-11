from django.db import models
from django.utils.translation import gettext_lazy


class CompanySettings(models.Model):
    company_name = models.CharField(
        verbose_name=gettext_lazy("Company name"),
        max_length=255,
    )

    short_company_name = models.CharField(
        verbose_name=gettext_lazy("Short company name"),
        max_length=255,
        blank=True,
    )

    tax_id = models.CharField(
        verbose_name=gettext_lazy("Tax ID"),
        max_length=100,
    )

    tax_registration_reason_code = models.CharField(
        verbose_name=gettext_lazy("Tax registration reason code"),
        max_length=100,
        blank=True,
    )

    state_registration_number = models.CharField(
        verbose_name=gettext_lazy("State registration number"),
        max_length=100,
        blank=True,
    )

    legal_address = models.TextField(verbose_name=gettext_lazy("Legal address"))

    actual_address = models.TextField(
        verbose_name=gettext_lazy("Actual address"),
        blank=True,
    )

    bank_name = models.CharField(
        verbose_name=gettext_lazy("Bank name"),
        max_length=255,
    )

    bank_account = models.CharField(
        verbose_name=gettext_lazy("Bank account"),
        max_length=255,
    )

    bank_code = models.CharField(
        verbose_name=gettext_lazy("Bank code"),
        max_length=100,
        blank=True,
    )

    correspondent_account = models.CharField(
        verbose_name=gettext_lazy("Correspondent account"),
        max_length=255,
        blank=True,
    )

    phone = models.CharField(
        verbose_name=gettext_lazy("Phone"),
        max_length=100,
        blank=True,
    )

    email = models.EmailField(
        verbose_name=gettext_lazy("Email"),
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
        verbose_name = gettext_lazy("Company settings")
        verbose_name_plural = gettext_lazy("Company settings")

    def __str__(self):
        return self.company_name
