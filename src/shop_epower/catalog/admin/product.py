from django.contrib import admin
from django.utils.translation import gettext, gettext_lazy

from shop_epower.catalog.admin.image_inline import ProductImageInline
from shop_epower.catalog.models import Product
from shop_epower.suppliers.services.pricing import recalc_product_base_price


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'brand',
        'category',
        'manufacturer_article',
        'unit_type',
        'is_active',
        'created_at',
        'base_price_display',
    )

    list_filter = (
        'brand',
        'category',
        'unit_type',
        'is_active',
    )

    search_fields = (
        'name',
        'manufacturer_article',
        'slug',
    )

    prepopulated_fields = {
        'slug': ('name',)
    }

    ordering = ('name',)

    readonly_fields = (
        'id',
        'created_at',
        'updated_at',
        'base_price_display',
    )

    fieldsets = (
        (gettext_lazy('Main info'), {
            'fields': (
                'name',
                'slug',
                'brand',
                'category',
                'manufacturer_article',
                'unit_type',
                'description',
                'base_price',
                'is_active',
            )
        }),
        (gettext_lazy('System info'), {
            'fields': (
                'id',
                'created_at',
                'updated_at',
            )
        }),
    )

    inlines = [
        ProductImageInline,
    ]

    actions = ['deactivate_products', 'recalculate_base_price']

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description=gettext_lazy('Deactivate selected products'))
    def deactivate_products(self, request, queryset):
        queryset.update(is_active=False)

    @admin.action(description=gettext_lazy('Recalculate base price for selected products'))
    def recalculate_base_price(self, request, queryset):
        for product in queryset:
            recalc_product_base_price(product)
        self.message_user(request, gettext("Base prices recalculated for %(count)s products") % {"count": queryset.count()})

    @admin.display(description=gettext_lazy('Base Price'))
    def base_price_display(self, obj):
        return f"{obj.base_price} BYN"

    # Добавляем help_text для поля base_price
    def formfield_for_dbfield(self, db_field, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, **kwargs)
        if db_field.name == 'base_price':
            formfield.help_text = gettext("Price in BYN (Belarusian rubles)")
        return formfield