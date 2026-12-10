from django.apps import AppConfig
from django.utils.translation import gettext_lazy


class CoreConfig(AppConfig):
    name = 'shop_epower.core'
    verbose_name = gettext_lazy("Core")
