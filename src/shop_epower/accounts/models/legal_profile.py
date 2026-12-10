from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from shop_epower.accounts.models.user import User


class LegalProfileType(models.TextChoices):
    LEGAL_ENTITY = 'legal_entity', _('Legal entity')
    INDIVIDUAL_ENTREPRENEUR = 'individual_entrepreneur', _('Individual entrepreneur')

class LegalProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='legal_profile', verbose_name=_('User'))
    is_legal_entity = models.BooleanField(default=False, verbose_name=_('Represents a legal entity / sole proprietor'))
    company_name = models.CharField(max_length=255, blank=True, verbose_name=_('Company name'))
    tax_id = models.CharField(max_length=20, blank=True, verbose_name=_('Tax ID (UNP / INN)'))
    legal_address = models.TextField(blank=True, verbose_name=_('Legal address'))
    bank_name = models.CharField(max_length=255, blank=True, verbose_name=_('Bank'))
    bank_account = models.CharField(max_length=50, blank=True, verbose_name=_('Bank account'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created at'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated at'))

    class Meta:
        verbose_name = _('Legal profile')
        verbose_name_plural = _('Legal profiles')

    def __str__(self):
        return self.company_name or gettext("Legal profile for %(email)s") % {"email": self.user.email}
