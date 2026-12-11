from django.test import TestCase
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.catalog.tests.helpers import (
    create_test_brand,
    create_test_category,
    create_test_product,
)
from shop_epower.suppliers.tests.helpers import (
    create_test_supplier,
    create_test_supplier_product,
)


class TestsSuppliersAPI(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user(
            email="supplier-api@example.com",
            username="supplier-api",
            password="testpass123",
        )

        cls.brand = create_test_brand(
            name="Supplier API Brand",
        )

        cls.category = create_test_category(
            name="Supplier API Category",
        )

        cls.product = create_test_product(
            name="Supplier API Product",
            brand=cls.brand,
            category=cls.category,
            manufacturer_article="SUPPLIER-API-001",
            base_price="100.00",
        )

        cls.supplier = create_test_supplier(
            name="Supplier API",
            is_own=False,
            is_active=True,
        )

        cls.supplier_product = create_test_supplier_product(
            supplier=cls.supplier,
            product=cls.product,
            supplier_article="SUP-API-001",
            stock_quantity=10,
            lead_time_days=3,
            is_active=True,
        )

    def setUp(self):
        self.client = APIClient()

    # Проверяем suppliers list API:
    # авторизованный пользователь может получить список активных поставщиков.
    def test_suppliers_list_api_returns_active_suppliers(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/suppliers/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.supplier.id)
        self.assertEqual(response.data[0]["name"], "Supplier API")

    # Проверяем suppliers API auth:
    # неавторизованный пользователь не может получить список поставщиков.
    def test_suppliers_list_api_requires_authentication(self):
        response = self.client.get(
            "/api/suppliers/",
        )

        self.assertEqual(response.status_code, 401)

    # Проверяем supplier detail API:
    # авторизованный пользователь может получить активного поставщика по id.
    def test_supplier_detail_api_returns_supplier(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            f"/api/suppliers/{self.supplier.id}/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.supplier.id)
        self.assertEqual(response.data["name"], "Supplier API")

    # Проверяем suppliers API filtering:
    # неактивные поставщики не попадают в список.
    def test_suppliers_list_api_excludes_inactive_suppliers(self):
        create_test_supplier(
            name="Inactive Supplier API",
            is_own=False,
            is_active=False,
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/suppliers/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.supplier.id)

    # Проверяем supplier products list API:
    # авторизованный пользователь может получить список активных supplier products.
    def test_supplier_products_list_api_returns_active_items(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/supplier-products/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.supplier_product.id)
        self.assertEqual(response.data[0]["supplier_name"], "Supplier API")
        self.assertEqual(response.data[0]["product_name"], "Supplier API Product")

    # Проверяем supplier products API auth:
    # неавторизованный пользователь не может получить supplier products.
    def test_supplier_products_list_api_requires_authentication(self):
        response = self.client.get(
            "/api/supplier-products/",
        )

        self.assertEqual(response.status_code, 401)

    # Проверяем supplier product detail API:
    # авторизованный пользователь может получить supplier product по id.
    def test_supplier_product_detail_api_returns_item(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            f"/api/supplier-products/{self.supplier_product.id}/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.supplier_product.id)
        self.assertEqual(response.data["supplier_name"], "Supplier API")
        self.assertEqual(response.data["product_name"], "Supplier API Product")

    # Проверяем supplier products API filtering:
    # неактивные supplier products не попадают в список.
    def test_supplier_products_list_api_excludes_inactive_items(self):
        create_test_supplier_product(
            supplier=self.supplier,
            product=self.product,
            supplier_article="SUP-API-INACTIVE-001",
            stock_quantity=5,
            lead_time_days=5,
            is_active=False,
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/supplier-products/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.supplier_product.id)

    # Проверяем supplier products API filtering:
    # товары неактивных поставщиков не попадают в список.
    def test_supplier_products_list_api_excludes_items_from_inactive_suppliers(self):
        inactive_supplier = create_test_supplier(
            name="Inactive Parent Supplier API",
            is_own=False,
            is_active=False,
        )

        create_test_supplier_product(
            supplier=inactive_supplier,
            product=self.product,
            supplier_article="SUP-API-INACTIVE-PARENT-001",
            stock_quantity=5,
            lead_time_days=5,
            is_active=True,
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/supplier-products/",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.supplier_product.id)