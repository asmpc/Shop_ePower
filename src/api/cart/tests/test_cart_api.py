from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from shop_epower.catalog.tests.helpers import (
    create_test_brand,
    create_test_category,
    create_test_product,
)


class TestCartAPI(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.brand = create_test_brand(
            name="Test brand",
            slug="test-brand",
        )

        cls.category = create_test_category(
            name="Test category",
            slug="test-category",
        )

        cls.product = create_test_product(
            name="Test product",
            slug="test-product",
            brand=cls.brand,
            category=cls.category,
            manufacturer_article="ART-001",
            base_price=Decimal("10.00"),
        )

    # Проверяем, что новый пользователь получает пустую корзину:
    # - items пустой список
    # - total_price = 0
    # - total_quantity = 0
    def test_cart_detail_returns_empty_cart(self):
        response = self.client.get(
            reverse("api-cart-detail")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["items"],
            [],
        )

        self.assertEqual(
            response.data["total_price"],
            "0.00",
        )

        self.assertEqual(
            response.data["total_quantity"],
            0,
        )

    # Проверяем добавление товара в корзину через API:
    # создаётся CartItem, увеличивается total_quantity,
    # и в ответе появляется один элемент.
    def test_cart_add_item(self):

        with patch(
                "shop_epower.cart.services.get_product_inventory_public",
                return_value={
                    "own_stock": 10,
                    "supplier_stock": 0,
                    "total_available": 10,
                    "min_lead_time": None,
                    "in_stock": True,
                },
        ):
            response = self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 2,
                },
                format="json",
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            response.data["total_quantity"],
            2,
        )

        self.assertEqual(
            len(response.data["items"]),
            1,
        )

    # Проверяем, что повторное добавление того же товара
    # увеличивает quantity, а не создаёт новый элемент.
    def test_cart_add_same_product_increases_quantity(self):

        with patch(
                "shop_epower.cart.services.get_product_inventory_public",
                return_value={
                    "own_stock": 10,
                    "supplier_stock": 0,
                    "total_available": 10,
                    "min_lead_time": None,
                    "in_stock": True,
                },
        ):
            self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 2,
                },
                format="json",
            )

            response = self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 3,
                },
                format="json",
            )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["total_quantity"], 5)
        self.assertEqual(response.data["items"][0]["quantity"], 5)

    # Проверяем удаление товара из корзины:
    # после удаления корзина становится пустой,
    # суммарное количество товаров становится равным нулю.
    def test_cart_remove_item(self):

        with patch(
                "shop_epower.cart.services.get_product_inventory_public",
                return_value={
                    "own_stock": 10,
                    "supplier_stock": 0,
                    "total_available": 10,
                    "min_lead_time": None,
                    "in_stock": True,
                },
        ):
            self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 2,
                },
                format="json",
            )

        response = self.client.post(
            reverse("api-cart-remove"),
            {
                "product": str(self.product.id),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["total_quantity"],
            0,
        )

        self.assertEqual(
            len(response.data["items"]),
            0,
        )

    # Проверяем очистку корзины:
    # все товары удаляются, total_price и total_quantity обнуляются.
    def test_cart_clear(self):

        with patch(
            "shop_epower.cart.services.get_product_inventory_public",
            return_value={
                "own_stock": 10,
                "supplier_stock": 0,
                "total_available": 10,
                "min_lead_time": None,
                "in_stock": True,
            },
        ):
            self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 2,
                },
                format="json",
            )

        response = self.client.post(
            reverse("api-cart-clear"),
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["items"],
            [],
        )

        self.assertEqual(
            response.data["total_price"],
            "0.00",
        )

        self.assertEqual(
            response.data["total_quantity"],
            0,
        )

    # Проверяем, что нельзя добавить товара больше, чем есть в наличии.
    def test_cart_add_exceeds_stock_fails(self):

        with patch(
                "shop_epower.cart.services.get_product_inventory_public",
                return_value={
                    "own_stock": 1,
                    "supplier_stock": 0,
                    "total_available": 1,
                    "min_lead_time": None,
                    "in_stock": True,
                },
        ):
            response = self.client.post(
                reverse("api-cart-add"),
                {
                    "product": str(self.product.id),
                    "quantity": 5,
                },
                format="json",
            )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


