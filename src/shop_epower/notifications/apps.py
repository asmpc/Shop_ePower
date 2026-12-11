from django.apps import AppConfig
from django.utils.translation import gettext_lazy


class NotificationsConfig(AppConfig):
    name = 'shop_epower.notifications'
    verbose_name = gettext_lazy("Notifications")
