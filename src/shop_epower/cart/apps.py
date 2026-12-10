from django.apps import AppConfig
from django.utils.translation import gettext_lazy


class CartConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "shop_epower.cart"
    verbose_name = gettext_lazy("Cart")
