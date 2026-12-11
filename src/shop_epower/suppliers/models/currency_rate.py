from django.db import models
from django.utils.translation import gettext_lazy


class CurrencyRate(models.Model):
    CURRENCY_CHOICES = [
        ('RUB', 'RUB'),
        ('USD', 'USD'),
    ]

    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        unique=True,
        verbose_name=gettext_lazy('Currency'),
    )

    rate_to_base_currency = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        help_text=(
            gettext_lazy(
                "Enter the rate as: 1 unit of the selected currency = X units of the base currency. "
                "For example: 1 RUB = 0.038700 BYN."
            )
        ),
        verbose_name=gettext_lazy('Rate to base currency'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=gettext_lazy('Updated at'),
    )

    class Meta:
        verbose_name = gettext_lazy('Currency Rate')
        verbose_name_plural = gettext_lazy('Currency Rates')

    def __str__(self):
        return f"{self.currency}: {self.rate_to_base_currency}"