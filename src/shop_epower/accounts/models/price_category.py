from django.db import models
from django.utils.translation import gettext_lazy as _


class PriceCategory(models.Model):

    name = models.CharField(max_length=100, unique=True, verbose_name=_('Name'))
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_('Discount percent'))

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created at'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated at'))

    class Meta:
        ordering = ['id']
        verbose_name = _('Price category')
        verbose_name_plural = _('Price categories')

    def __str__(self):
        return f'{self.name} ({self.discount_percent}%)'
