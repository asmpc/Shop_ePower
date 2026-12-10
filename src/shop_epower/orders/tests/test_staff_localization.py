from decimal import Decimal
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import create_test_manager, create_test_user
from shop_epower.cart.tests.helpers import create_test_cart_with_item
from shop_epower.catalog.tests.helpers import create_test_product
from shop_epower.finance.services import create_personal_customer_account
from shop_epower.orders.models import (
    OrderItem,
    OrderItemChangeType,
    OrderStatus,
    OrderStockReservation,
)
from shop_epower.orders.services import (
    create_order_from_cart,
    reserve_stock_for_order_item,
)
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.suppliers.tests.helpers import (
    create_test_supplier,
    create_test_supplier_product,
)


class TestsStaffOrderLocalization(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user()
        cls.manager = create_test_manager()
        cls.account = create_personal_customer_account(user=cls.user)
        cls.order = create_test_order(
            user=cls.user,
            customer_account=cls.account,
            status=OrderStatus.PROCESSING,
            total_price=Decimal("760.00"),
            order_comment="Original customer comment",
        )
        cls.product = create_test_product(
            name="Original product snapshot",
            base_price=Decimal("100.00"),
        )
        cls.item = OrderItem.objects.create(
            order=cls.order,
            product=cls.product,
            product_name=cls.product.name,
            unit_price=Decimal("100.00"),
            quantity=7,
            total_price=Decimal("700.00"),
            currency_snapshot=cls.order.currency_snapshot,
        )
        second_product = create_test_product(
            brand=cls.product.brand,
            category=cls.product.category,
            manufacturer_article="SECOND-001",
            base_price=Decimal("30.00"),
        )
        OrderItem.objects.create(
            order=cls.order,
            product=second_product,
            product_name=second_product.name,
            unit_price=Decimal("30.00"),
            quantity=2,
            total_price=Decimal("60.00"),
            currency_snapshot=cls.order.currency_snapshot,
        )
        cls.source = create_test_supplier_product(
            supplier=create_test_supplier(is_own=True),
            product=cls.product,
            supplier_price=Decimal("100.00"),
            stock_quantity=0,
        )
        cls.reservation = OrderStockReservation.objects.create(
            order_item=cls.item,
            supplier_product=cls.source,
            quantity=7,
        )

    def setUp(self):
        self.client.force_login(self.manager)

    def test_staff_pages_and_embedded_forms_follow_language_cookie(self):
        expected = {
            "ru": (
                "Управление заказами", "Финансовая сводка", "Сумма назначения",
                "Причина изменения", "В ОБРАБОТКЕ", "Самовывоз",
                "Неоплаченные отгруженные заказы",
            ),
            "en": (
                "Order Management", "Financial summary", "Amount to assign",
                "Reason for change", "PROCESSING", "Pickup",
                "Unpaid shipped orders",
            ),
        }
        for language, labels in expected.items():
            with self.subTest(language=language):
                self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                listing = self.client.get(reverse("orders:manager_order_list"))
                self.assertContains(listing, labels[0])
                detail = self.client.get(reverse(
                    "orders:manager_order_detail", kwargs={"pk": self.order.pk},
                ))
                for label in labels[1:6]:
                    self.assertContains(detail, label)
                self.assertContains(detail, self.product.name)
                self.assertContains(detail, self.order.order_comment)
                self.assertEqual(
                    str(detail.context["assignment_form"].fields["amount"].label),
                    labels[2],
                )
                unpaid = self.client.get(reverse("orders:manager_unpaid_order_list"))
                self.assertContains(unpaid, labels[6])
                self.assertEqual(self.order.status, OrderStatus.PROCESSING)

    def test_quantity_validation_success_and_history_are_localized(self):
        expected = {
            "ru": ("Обязательное поле.", "Количество в позиции заказа уменьшено.", "Уменьшено"),
            "en": ("This field is required.", "Order item quantity reduced.", "Reduced"),
        }
        url = reverse("orders:manager_reduce_order_item", kwargs={"pk": self.item.pk})
        for language, new_quantity in (("ru", 6), ("en", 5)):
            with self.subTest(language=language):
                self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                old_quantity = self.item.quantity
                invalid = self.client.post(url, {"new_quantity": new_quantity})
                self.assertContains(invalid, expected[language][0])
                self.item.refresh_from_db()
                self.assertEqual(self.item.quantity, old_quantity)

                reason = f"Original {language} manager comment"
                response = self.client.post(
                    url, {"new_quantity": new_quantity, "reason": reason}, follow=True,
                )
                self.assertContains(response, expected[language][1])
                self.assertContains(response, expected[language][2])
                self.assertContains(response, reason)
                self.item.refresh_from_db()
                self.order.refresh_from_db()
                self.source.refresh_from_db()
                self.reservation.refresh_from_db()
                self.account.refresh_from_db()
                self.assertEqual(self.item.quantity, new_quantity)
                self.assertEqual(self.reservation.quantity, new_quantity)
                self.assertEqual(self.source.stock_quantity, 7 - new_quantity)
                self.assertEqual(self.order.total_price, Decimal(new_quantity * 100 + 60))
                change = self.order.item_changes.order_by("-pk").first()
                self.assertEqual(change.change_type, OrderItemChangeType.REDUCED)
                self.assertEqual(change.reason, reason)
                self.assertEqual(change.changed_by_id, self.manager.pk)
                self.assertEqual(self.account.available_balance, Decimal("0.00"))
                self.assertFalse(self.account.transactions.exists())

    def test_api_errors_follow_language_and_preserve_technical_fields(self):
        api = APIClient()
        expected = {
            "ru": (
                "Новое количество должно быть положительным целым числом меньше текущего количества.",
                "Доступ запрещён.",
            ),
            "en": (
                "New quantity must be a positive integer below the current quantity.",
                "Permission denied.",
            ),
        }
        for language, (validation, denied) in expected.items():
            with self.subTest(language=language):
                api.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                api.force_authenticate(self.manager)
                response = api.post(
                    reverse("api_orders:manage-reduce-order-item", kwargs={"item_id": self.item.pk}),
                    {"new_quantity": 7, "reason": "Original reason"}, format="json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data, {"detail": [validation]})
                detail = api.get(reverse(
                    "api_orders:manage-detail", kwargs={"order_id": self.order.pk},
                ))
                self.assertEqual(detail.data["status"], "processing")
                item_data = next(item for item in detail.data["items"] if item["id"] == self.item.pk)
                self.assertEqual(item_data["product_name"], self.product.name)
                api.force_authenticate(self.user)
                response = api.get(reverse("api_orders:manage-list"))
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data, {"detail": denied})
                self.item.refresh_from_db()
                self.source.refresh_from_db()
                self.assertEqual(self.item.quantity, 7)
                self.assertEqual(self.source.stock_quantity, 0)
                self.assertFalse(self.order.item_changes.exists())

    def test_stock_error_formats_product_data_in_both_languages(self):
        for language, prefix in (
            ("ru", "Недостаточно доступного товара: "),
            ("en", "Not enough stock for product: "),
        ):
            with self.subTest(language=language), override(language):
                with self.assertRaises(ValidationError) as error:
                    reserve_stock_for_order_item(product=self.product, quantity=1)
                self.assertEqual(error.exception.messages, [prefix + self.product.name])
                self.source.refresh_from_db()
                self.assertEqual(self.source.stock_quantity, 0)

    @patch("shop_epower.orders.services.notify_managers_about_new_order.delay")
    @patch("shop_epower.orders.services.send_customer_order_created_email.delay")
    def test_notification_callback_retains_checkout_language(
        self, customer_email, manager_notification,
    ):
        self.source.stock_quantity = 2
        self.source.save(update_fields=["stock_quantity"])
        cart = create_test_cart_with_item(
            user=self.user, product=self.product, quantity=1,
            price_snapshot=Decimal("100.00"),
        )
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            with override("ru"):
                order = create_order_from_cart(user=self.user, cart=cart)
        customer_email.assert_not_called()
        manager_notification.assert_not_called()
        with override("en"):
            for callback in callbacks:
                callback()
        customer_email.assert_called_once_with(order.id, language="ru")
        manager_notification.assert_called_once_with(order.id)
