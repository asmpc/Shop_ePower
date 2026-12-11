from django.apps import AppConfig
from django.utils.translation import gettext_lazy


class FinanceConfig(AppConfig):
    name = "shop_epower.finance"
    verbose_name = gettext_lazy("Finance")
