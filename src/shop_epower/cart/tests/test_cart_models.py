from decimal import Decimal

from django.test import TestCase

from shop_epower.cart.models import Cart, CartItem
from shop_epower.catalog.tests.helpers import (
    create_test_brand,
    create_test_category,
    create_test_product,
)


class TestCartModels(TestCase):

    # Проверяем, что property total_price у CartItem корректно рассчитывает
    # итоговую стоимость как price_snapshot * quantity.
    # Это важно, потому что в корзине используется зафиксированная цена (snapshot),
    # а не текущая цена товара.
    def test_cart_item_total_price(self):
        brand = create_test_brand(
            name="Test brand",
            slug="test-brand",
        )

        category = create_test_category(
            name="Test category",
            slug="test-category",
        )

        product = create_test_product(
            name="Test product",
            slug="test-product",
            brand=brand,
            category=category,
            manufacturer_article="ART-001",
            base_price=Decimal("10.00"),
        )

        cart = Cart.objects.create(
            session_key="test-session",
        )

        item = CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=3,
            price_snapshot=Decimal("10.00"),
            currency_snapshot="BYN",
        )

        self.assertEqual(
            item.total_price,
            Decimal("30.00"),
        )