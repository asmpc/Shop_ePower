from decimal import Decimal

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.cart.tests.helpers import (
    create_test_cart,
    create_test_cart_with_item,
)
from shop_epower.catalog.tests.helpers import (
    create_test_brand,
    create_test_category,
    create_test_product,
)
from shop_epower.finance.models import AccountTransaction
from shop_epower.finance.services import create_personal_customer_account
from shop_epower.orders.models import Order
from shop_epower.payments.models import (
    Invoice,
    Payment,
    PaymentMethod,
)
from shop_epower.suppliers.tests.helpers import (
    create_test_supplier,
    create_test_supplier_product,
)


@override_settings(LANGUAGE_CODE="en")
class TestsCheckoutAPI(TestCase):

    def setUp(self):
        self.user = create_test_user(
            email="api@example.com",
            username="test_api",
            password="testpass123",
            first_name="John",
            last_name="Doe",
            phone="+10000000007",
        )

        create_personal_customer_account(user=self.user)

        self.brand = create_test_brand(
            name="API Brand",
        )

        self.category = create_test_category(
            name="API Category",
        )

        self.client = APIClient()

    # Проверяем, что checkout API требует авторизацию:
    # неавторизованный пользователь не может оформить заказ.
    def test_checkout_api_requires_authentication(self):

        response = self.client.post(
            "/api/orders/checkout/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    # Проверяем оформление заказа через API:
    # заказ создаётся, выбранный способ оплаты сохраняется.
    # Payment, Invoice и финансовые операции не создаются,
    # доступный баланс и долг остаются нулевыми.
    @override_settings(LANGUAGE_CODE="en")
    def test_checkout_api_creates_order(self):

        self.client.force_authenticate(user=self.user)

        product = create_test_product(
            name="API Product",
            brand=self.brand,
            category=self.category,
            manufacturer_article="API-001",
            base_price=Decimal("50.00"),
        )

        supplier = create_test_supplier(
            name="API Supplier",
            is_own=True,
            is_active=True,
        )

        create_test_supplier_product(
            supplier=supplier,
            product=product,
            supplier_article="API-SUP-001",
            stock_quantity=10,
            lead_time_days=0,
            is_active=True,
        )

        create_test_cart_with_item(
            user=self.user,
            product=product,
            quantity=2,
            price_snapshot=Decimal("50.00"),
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.INVOICE,
            },
            format="json",
        )

        order = Order.objects.get(
            pk=response.data["order_id"],
        )

        self.assertEqual(
            order.payment_method,
            PaymentMethod.INVOICE,
        )
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(Invoice.objects.count(), 0)
        self.assertEqual(AccountTransaction.objects.count(), 0)
        self.assertEqual(
            order.customer_account.available_balance,
            Decimal("0.00"),
        )
        self.assertEqual(
            order.customer_account.debt_balance,
            Decimal("0.00"),
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn("order_id", response.data)
        self.assertEqual(response.data["total_price"], "100.00")

        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)

    # Проверяем, что checkout API не оформляет пустую корзину:
    # если активная корзина есть, но товаров в ней нет,
    # endpoint возвращает HTTP 400 и заказ не создаётся.
    def test_checkout_api_fails_with_empty_cart(self):

        self.client.force_authenticate(user=self.user)

        create_test_cart(
            user=self.user,
            is_active=True,
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    # Проверяем checkout delivery flow:
    # checkout API сохраняет delivery данные
    # в созданном заказе.
    def test_checkout_api_saves_delivery_data(self):

        self.client.force_authenticate(user=self.user)

        product = create_test_product(
            name="API Product",
            brand=self.brand,
            category=self.category,
            manufacturer_article="API-001",
            base_price=Decimal("50.00"),
        )

        supplier = create_test_supplier(
            name="API Supplier",
            is_own=True,
            is_active=True,
        )

        create_test_supplier_product(
            supplier=supplier,
            product=product,
            supplier_article="API-SUP-001",
            stock_quantity=10,
            lead_time_days=0,
            is_active=True,
        )

        create_test_cart_with_item(
            user=self.user,
            product=product,
            quantity=2,
            price_snapshot=Decimal("50.00"),
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {
                "delivery_method": "shipping",
                "delivery_provider": "post",
                "delivery_address": "API address",
                "delivery_comment": "API comment",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        order = Order.objects.get(
            id=response.data["order_id"],
        )

        self.assertEqual(order.delivery_method, "shipping")
        self.assertEqual(order.delivery_provider, "post")
        self.assertEqual(order.delivery_address, "API address")
        self.assertEqual(order.delivery_comment, "API comment")

    # Проверяем, что checkout API
    # не позволяет оформить заказ
    # с неполным профилем.
    @override_settings(LANGUAGE_CODE="en")
    def test_checkout_api_requires_complete_profile(self):

        self.user.first_name = ""
        self.user.save(
            update_fields=["first_name"],
        )

        self.client.force_authenticate(
            user=self.user,
        )

        product = create_test_product(
            name="API Product",
            brand=self.brand,
            category=self.category,
            manufacturer_article="API-001",
            base_price=Decimal("50.00"),
        )

        supplier = create_test_supplier(
            name="API Supplier",
            is_own=True,
            is_active=True,
        )

        supplier_product = create_test_supplier_product(
            supplier=supplier,
            product=product,
            supplier_article="API-SUP-001",
            stock_quantity=10,
            lead_time_days=0,
            is_active=True,
        )

        cart = create_test_cart_with_item(
            user=self.user,
            product=product,
            quantity=2,
            price_snapshot=Decimal("50.00"),
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            400,
        )

        self.assertEqual(
            Order.objects.count(),
            0,
        )

        supplier_product.refresh_from_db()

        self.assertEqual(
            supplier_product.stock_quantity,
            10,
        )

        cart.refresh_from_db()

        self.assertTrue(
            cart.is_active,
        )

        self.assertEqual(
            response.data["detail"],
            [
                "Complete your profile before placing an order."
            ],
        )

    # Проверяем временный запрет онлайн-оплаты:
    # даже с полноценной корзиной API отклоняет этот способ.
    # Заказ и финансовые записи не создаются,
    # корзина остаётся активной.
    def test_checkout_api_rejects_online_payment(self):
        self.client.force_authenticate(user=self.user)

        product = create_test_product(
            name="API Online Product",
            brand=self.brand,
            category=self.category,
            manufacturer_article="API-ONLINE-001",
            base_price=Decimal("50.00"),
        )

        supplier = create_test_supplier()

        create_test_supplier_product(
            supplier=supplier,
            product=product,
            stock_quantity=10,
        )

        cart = create_test_cart_with_item(
            user=self.user,
            product=product,
            quantity=2,
            price_snapshot=Decimal("50.00"),
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.ONLINE,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("payment_method", response.data)

        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(Invoice.objects.count(), 0)
        self.assertEqual(AccountTransaction.objects.count(), 0)

        cart.refresh_from_db()

        self.assertTrue(cart.is_active)

    # Проверяем совместимость доставки и оплаты:
    # оплату при получении нельзя выбрать для доставки.
    # Отклонённый запрос не создаёт заказ и финансовые записи,
    # а корзина остаётся активной.
    @override_settings(LANGUAGE_CODE="en")
    def test_checkout_api_rejects_payment_on_receipt_with_shipping(self):
        self.client.force_authenticate(user=self.user)

        product = create_test_product(
            name="API Shipping Product",
            brand=self.brand,
            category=self.category,
            manufacturer_article="API-SHIPPING-001",
            base_price=Decimal("50.00"),
        )

        supplier = create_test_supplier()

        create_test_supplier_product(
            supplier=supplier,
            product=product,
            stock_quantity=10,
        )

        cart = create_test_cart_with_item(
            user=self.user,
            product=product,
            quantity=2,
            price_snapshot=Decimal("50.00"),
        )

        response = self.client.post(
            "/api/orders/checkout/",
            {
                "delivery_method": "shipping",
                "delivery_provider": "post",
                "delivery_address": "API address",
                "payment_method": PaymentMethod.ON_RECEIPT,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data["detail"],
            ["Payment on receipt is allowed only for pickup."],
        )

        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(Invoice.objects.count(), 0)
        self.assertEqual(AccountTransaction.objects.count(), 0)

        cart.refresh_from_db()

        self.assertTrue(cart.is_active)
