from django.db import models
from django.utils.translation import gettext_lazy

from shop_epower.catalog.models import Category


class CategoryMarkup(models.Model):
    category = models.OneToOneField(
        Category,
        on_delete=models.CASCADE,
        related_name="markup",
        verbose_name=gettext_lazy('Category'),
    )

    percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text=gettext_lazy('Markup percent for this category.'),
        verbose_name=gettext_lazy('Markup percent'),
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=gettext_lazy('Is active'),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=gettext_lazy('Created at'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=gettext_lazy('Updated at'),
    )

    class Meta:
        verbose_name = gettext_lazy('Category Markup')
        verbose_name_plural = gettext_lazy('Category Markups')

    def __str__(self):
        return f"{self.category.name}: {self.percent}%"