from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from shop_epower.accounts.models.price_category import PriceCategory


class Role(models.TextChoices):
    CLIENT = 'client', _('Client')
    MANAGER = 'manager', _('Manager')
    ADMIN = 'admin', _('Admin')

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name=_('Email'))
    phone = models.CharField(max_length=20, blank=True, verbose_name=_('Phone'))
    price_category = models.ForeignKey(
        PriceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('Price category'),
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT, verbose_name=_('Role'))

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def __str__(self):
        return self.email
