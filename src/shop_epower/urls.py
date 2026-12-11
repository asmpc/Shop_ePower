from django.urls import include, path

urlpatterns = [

    path(
        '',
        include('shop_epower.core.urls'),
    ),

    path("i18n/", include("django.conf.urls.i18n")),

    path('accounts/', include('shop_epower.accounts.urls')),

    path('catalog/', include('shop_epower.catalog.urls')),

    path("cart/", include("shop_epower.cart.urls")),

    path("orders/", include("shop_epower.orders.urls")),

    path("chat/", include("shop_epower.chat.urls")),

    path("finance/", include("shop_epower.finance.urls")),

    path("payments/", include("shop_epower.payments.urls")),
]
