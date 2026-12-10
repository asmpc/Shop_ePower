from django.db import models
from django.utils.translation import gettext_lazy


class GlobalMarkup(models.Model):
    """
    Централизованное место для хранения процентной наценки.
    В будущем можно расширить на группы товаров.
    """
    name = models.CharField(max_length=255, default="Default", unique=True, verbose_name=gettext_lazy('Name'))
    percent = models.DecimalField(max_digits=5, decimal_places=2, default=20, verbose_name=gettext_lazy('Markup percent'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=gettext_lazy('Created at'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=gettext_lazy('Updated at'))

    class Meta:
        verbose_name = gettext_lazy("Global markup")
        verbose_name_plural = gettext_lazy("Global markups")

    def __str__(self):
        return f"{self.name} ({self.percent}%)"