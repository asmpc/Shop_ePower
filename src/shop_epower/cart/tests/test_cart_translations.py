from decimal import Decimal

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils.html import strip_tags

from shop_epower.catalog.tests.helpers import create_test_product
from shop_epower.suppliers.tests.helpers import (
    create_test_supplier,
    create_test_supplier_product,
)


class TestsCartTranslations(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = create_test_product(
            name="Atlas Switch",
            base_price=Decimal("10.00"),
        )
        supplier = create_test_supplier()
        create_test_supplier_product(
            supplier=supplier,
            product=cls.product,
            stock_quantity=5,
        )

    def test_cart_workflow_is_translated(self):
        # Один сценарий проверяет подписи, сообщения и сохранение сумм.
        labels = (
            ("Clear cart", "Очистить корзину"),
            ("Total quantity: 2", "Общее количество: 2"),
            (
                "Total price: 20.00 BYN",
                "Общая стоимость: 20,00 BYN",
            ),
            ("Remove", "Удалить"),
            ("Checkout", "Оформление заказа"),
            ("Delivery method", "Способ доставки"),
            ("Payment method", "Способ оплаты"),
            ("Place Order", "Оформить заказ"),
        )
        checkout_url = reverse("orders:checkout")

        for language, index in (("ru", 1), ("en", 0)):
            with self.subTest(language=language):
                self.client.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ] = language

                response = self.client.get(reverse("cart-detail"))

                self.assertEqual(response.status_code, 200)
                title = ("Cart", "Корзина")[index]
                self.assertContains(
                    response,
                    f"<title>{title}</title>",
                    html=True,
                )
                empty_message = ("Cart is empty", "Корзина пуста")[index]
                self.assertContains(response, empty_message)
                self.assertNotContains(
                    response,
                    f'action="{checkout_url}"',
                )

                response = self.client.post(
                    reverse("cart-add", args=[self.product.pk]),
                    {"quantity": 2},
                    follow=True,
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    (
                        "Product added to cart.",
                        "Товар добавлен в корзину.",
                    )[index],
                )
                self.assertContains(response, self.product.name)

                page_text = " ".join(
                    strip_tags(response.content.decode()).split()
                )
                for pair in labels:
                    self.assertIn(pair[index], page_text)

                for value in (
                    "pickup",
                    "shipping",
                    "on_receipt",
                    "invoice",
                    "online",
                ):
                    self.assertContains(response, f'value="{value}"')

                self.assertEqual(response.context["cart_total_quantity"], 2)
                self.assertEqual(
                    response.context["cart_total_price"],
                    Decimal("20.00"),
                )
                item = response.context["cart_items"].get()
                self.assertEqual(item.price_snapshot, Decimal("10.00"))
                self.assertEqual(item.currency_snapshot, "BYN")

                response = self.client.post(
                    reverse("cart-remove", args=[self.product.pk]),
                    {"quantity": 1},
                    follow=True,
                )

                self.assertContains(
                    response,
                    (
                        "Product removed from cart.",
                        "Товар удалён из корзины.",
                    )[index],
                )
                self.assertEqual(response.context["cart_total_quantity"], 1)
                self.assertEqual(
                    response.context["cart_total_price"],
                    Decimal("10.00"),
                )

                response = self.client.post(
                    reverse("cart-clear"),
                    follow=True,
                )

                self.assertContains(
                    response,
                    ("Cart cleared.", "Корзина очищена.")[index],
                )
                self.assertContains(response, empty_message)
                self.assertEqual(response.context["cart_total_quantity"], 0)
                self.assertEqual(response.context["cart_total_price"], 0)
