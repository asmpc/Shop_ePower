from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class ChatConfig(AppConfig):
    name = 'shop_epower.chat'
    verbose_name = _("Chat")
