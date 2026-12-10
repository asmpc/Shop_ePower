from django.contrib import admin
from django.utils.translation import gettext, gettext_lazy

from shop_epower.catalog.models import Product
from shop_epower.core.currency import get_base_currency
from shop_epower.suppliers.models import CurrencyRate
from shop_epower.suppliers.services.currency import CurrencyService


@admin.register(CurrencyRate)
class CurrencyRateAdmin(admin.ModelAdmin):
    list_display = (
        "currency",
        "rate_to_base_currency",
        "base_currency",
        "updated_at",
    )

    readonly_fields = (
        "base_currency",
        "updated_at",
    )

    fields = (
        "currency",
        "base_currency",
        "rate_to_base_currency",
        "updated_at",
    )

    def base_currency(self, obj):
        return get_base_currency()

    base_currency.short_description = gettext_lazy('Base currency')

    @admin.action(description=gettext_lazy('Recalculate base price for all products using current currency rates'))
    def recalculate_all_products(self, request, queryset):
        products = Product.objects.all()
        for product in products:
            CurrencyService.update_product_base_price(product)
        self.message_user(request, gettext("Base prices recalculated for %(count)s products") % {"count": products.count()})
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field is not None and db_field.name == "rate_to_base_currency":
            field.help_text = gettext(
                "Enter the rate as: 1 unit of the selected currency = X units of the base currency. "
                "For example: 1 RUB = 0.038700 BYN."
            )
        return field
