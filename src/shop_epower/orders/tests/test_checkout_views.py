from decimal import Decimal
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.messages import get_messages
from django.test import Client, TestCase
from django.urls import reverse

from shop_epower.accounts.tests.helpers import (
    create_test_user,
)
from shop_epower.cart.tests.helpers import (
    create_test_cart_with_item,
)
from shop_epower.catalog.tests.helpers import create_test_product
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


class TestsCheckoutViews(TestCase):

    def setUp(self):
        self.user = create_test_user(
            email="checkout-view@example.com",
            username="checkout-view",
            phone="+10000000050",
        )

        self.product = create_test_product(
            name="Checkout View Product",
            brand_name="Checkout View Brand",
            category_name="Checkout View Category",
            manufacturer_article="CHECKOUT-VIEW-001",
            base_price=Decimal("100.00"),
        )

        self.supplier = create_test_supplier(
            name="Checkout View Supplier",
        )

        self.supplier_product = create_test_supplier_product(
            supplier=self.supplier,
            product=self.product,
            supplier_article="SUP-CHECKOUT-VIEW-001",
            stock_quantity=10,
        )

        self.cart = create_test_cart_with_item(
            user=self.user,
            product=self.product,
            quantity=1,
            price_snapshot=Decimal("100.00"),
        )

    # Проверяем оформление заказа на сайте:
    # выбранный способ оплаты сохраняется в заказе,
    # но Payment не создаётся, потому что деньги ещё не получены.
    def test_checkout_saves_payment_choice_without_payment(self):
        create_personal_customer_account(user=self.user)

        self.client.force_login(self.user)

        response = self.client.post(
            reverse("orders:checkout"),
            data={
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.INVOICE,
            },
        )

        order = Order.objects.get(user=self.user)

        self.assertRedirects(
            response,
            reverse(
                "orders:success",
                kwargs={"order_id": order.pk},
            ),
            fetch_redirect_response=False,
        )

        self.assertEqual(
            Payment.objects.count(),
            0,
        )
        self.assertEqual(
            order.payment_method,
            PaymentMethod.INVOICE,
        )

        # Один созданный заказ показывается на обоих языках.
        success_url = reverse(
            "orders:success",
            kwargs={"order_id": order.pk},
        )

        for language, index in (("ru", 1), ("en", 0)):
            with self.subTest(language=language):
                self.client.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ] = language

                success_response = self.client.get(success_url)

                self.assertEqual(success_response.status_code, 200)

                title = ("Order created", "Заказ создан")[index]
                self.assertContains(
                    success_response,
                    f"<title>{title}</title>",
                    html=True,
                )
                self.assertContains(
                    success_response,
                    f"<h1>{title}</h1>",
                    html=True,
                )

                message = (
                    f"Your order #{order.pk} has been created successfully.",
                    f"Ваш заказ №{order.pk} успешно создан.",
                )[index]
                self.assertContains(
                    success_response,
                    f"<p>{message}</p>",
                    html=True,
                )
                self.assertContains(
                    success_response,
                    ("Back to cart", "Вернуться в корзину")[index],
                )

    # Проверяем оформление с выбором оплаты в офисе:
    # способ сохраняется в заказе, но деньги ещё не получены,
    # поэтому платёж и счёт на оплату не создаются.
    def test_checkout_with_office_payment_creates_no_payment(self):
        create_personal_customer_account(user=self.user)

        self.client.force_login(self.user)

        response = self.client.post(
            reverse("orders:checkout"),
            data={
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.ON_RECEIPT,
            },
        )

        order = Order.objects.get(user=self.user)

        self.assertRedirects(
            response,
            reverse(
                "orders:success",
                kwargs={"order_id": order.pk},
            ),
            fetch_redirect_response=False,
        )

        self.assertEqual(
            order.payment_method,
            PaymentMethod.ON_RECEIPT,
        )
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(Invoice.objects.count(), 0)

    # Проверяем временное ограничение online payment:
    # заказ и payment не должны создаваться,
    # пока интеграция с платежными сервисами не подключена.
    def test_checkout_with_online_payment_does_not_create_order(self):
        self.client.force_login(
            self.user,
        )

        response = self.client.post(
            reverse("orders:checkout"),
            data={
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.ONLINE,
            },
        )

        self.assertRedirects(
            response,
            reverse("cart-detail"),
        )

        self.assertEqual(
            Order.objects.count(),
            0,
        )

        self.assertEqual(
            Payment.objects.count(),
            0,
        )

        self.cart.refresh_from_db()

        self.assertTrue(
            self.cart.is_active,
        )

    # Проверяем, что пользователь с неполным профилем
    # не может оформить заказ.
    def test_checkout_with_incomplete_profile_redirects_to_profile_edit(self):

        self.user.first_name = ''
        self.user.save(
            update_fields=['first_name'],
        )

        self.client.force_login(
            self.user,
        )

        response = self.client.post(
            reverse("orders:checkout"),
            data={
                "delivery_method": "pickup",
                "payment_method": PaymentMethod.ON_RECEIPT,
            },
        )

        profile_edit_url = reverse(
            "accounts:profile_edit",
        )

        cart_url = reverse(
            "cart-detail",
        )

        expected_url = (
            f"{profile_edit_url}?"
            f"{urlencode({'next': cart_url})}"
        )

        self.assertRedirects(
            response,
            expected_url,
            fetch_redirect_response=False,
        )

        self.assertEqual(
            Order.objects.count(),
            0,
        )

        self.assertEqual(
            Payment.objects.count(),
            0,
        )

        self.cart.refresh_from_db()

        self.assertTrue(
            self.cart.is_active,
        )

    # Проверяем, что гость при попытке оформить заказ
    # перенаправляется на вход с возвратом в корзину.
    def test_guest_checkout_redirects_to_login_with_cart_next(self):
        response = self.client.post(
            reverse(
                "orders:checkout",
            ),
        )

        expected_url = (
            f"{reverse('accounts:login')}"
            f"?next={reverse('cart-detail')}"
        )

        self.assertRedirects(
            response,
            expected_url,
            fetch_redirect_response=False,
        )

    def test_checkout_rejections_are_translated(self):
        # Каждый отказ сохраняет корзину, её цену и остатки.
        cases = (
            (
                "profile",
                "pickup",
                PaymentMethod.ON_RECEIPT,
                (
                    "Complete your profile before placing an order.",
                    "Заполните профиль перед оформлением заказа.",
                ),
            ),
            (
                "online",
                "pickup",
                PaymentMethod.ONLINE,
                (
                    "Online payment integration is currently under approval. "
                    "At the moment you can pay by invoice or on receipt.",
                    "Подключение онлайн-оплаты находится на согласовании. "
                    "Сейчас вы можете оплатить по счёту или при получении.",
                ),
            ),
            (
                "payment_delivery",
                "shipping",
                PaymentMethod.ON_RECEIPT,
                (
                    "Payment on receipt is allowed only for pickup.",
                    "Оплата при получении доступна только при самовывозе.",
                ),
            ),
            (
                "account",
                "pickup",
                PaymentMethod.INVOICE,
                (
                    "Personal customer account is required to place an order.",
                    "Для оформления заказа необходим личный счёт клиента.",
                ),
            ),
            (
                "stock",
                "pickup",
                PaymentMethod.ON_RECEIPT,
                (
                    f"Not enough stock for product: {self.product.name}",
                    f"Недостаточно доступного товара: {self.product.name}",
                ),
            ),
        )

        first_name = self.user.first_name
        initial_stock = self.supplier_product.stock_quantity
        cart_url = reverse("cart-detail")
        profile_url = (
            f"{reverse('accounts:profile_edit')}?"
            f"{urlencode({'next': cart_url})}"
        )

        for scenario, delivery, payment, expected in cases:
            self.user.first_name = "" if scenario == "profile" else first_name
            self.user.save(update_fields=["first_name"])

            expected_stock = initial_stock

            # Счёт создаём после проверки его отсутствия:
            # теперь оформление должно остановиться на нехватке товара.
            if scenario == "stock":
                create_personal_customer_account(user=self.user)
                self.supplier_product.stock_quantity = 0
                self.supplier_product.save(update_fields=["stock_quantity"])
                expected_stock = 0

            for language, index in (("ru", 1), ("en", 0)):
                with self.subTest(scenario=scenario, language=language):
                    client = Client()
                    client.force_login(self.user)
                    client.cookies[
                        settings.LANGUAGE_COOKIE_NAME
                    ] = language

                    response = client.post(
                        reverse("orders:checkout"),
                        {
                            "delivery_method": delivery,
                            "payment_method": payment,
                        },
                    )

                    target_url = (
                        profile_url if scenario == "profile" else cart_url
                    )
                    self.assertRedirects(
                        response,
                        target_url,
                        fetch_redirect_response=False,
                    )
                    self.assertEqual(
                        [
                            str(message)
                            for message in get_messages(response.wsgi_request)
                        ],
                        [expected[index]],
                    )

                    self.assertFalse(Order.objects.exists())
                    self.assertFalse(Payment.objects.exists())
                    self.assertFalse(Invoice.objects.exists())

                    self.cart.refresh_from_db()
                    self.supplier_product.refresh_from_db()

                    self.assertTrue(self.cart.is_active)
                    self.assertEqual(
                        self.supplier_product.stock_quantity,
                        expected_stock,
                    )

                    item = self.cart.items.get()
                    self.assertEqual(item.quantity, 1)
                    self.assertEqual(item.price_snapshot, Decimal("100.00"))
                    self.assertEqual(item.currency_snapshot, "BYN")