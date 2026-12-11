from decimal import Decimal

from django.test import TestCase

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.core.currency import get_base_currency
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.payments.models import (
    PaymentMethod,
    PaymentProvider,
    PaymentStatus,
)
from shop_epower.payments.selectors import (
    get_payments_for_manager,
)
from shop_epower.payments.tests.helpers import create_test_payment


class TestsPaymentSelectors(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user(
            email="client@test.com",
            username="client",
            password="testpass123",
        )
        cls.order_cancelled = create_test_order(
            user=cls.user,
            customer_name="Cancelled Client",
            customer_email="cancelled@test.com",
            customer_phone="",
            total_price=Decimal("100.00"),
            currency_snapshot=get_base_currency(),
        )
        cls.order_paid = create_test_order(
            user=cls.user,
            customer_name="Paid Client",
            customer_email="paid@test.com",
            customer_phone="",
            total_price=Decimal("200.00"),
            currency_snapshot=get_base_currency(),
        )
        cls.cancelled_payment = create_test_payment(
            order=cls.order_cancelled,
            method=PaymentMethod.INVOICE,
            status=PaymentStatus.CANCELLED,
            provider=PaymentProvider.MANUAL,
            amount=Decimal("100.00"),
            currency_snapshot=get_base_currency(),
        )
        cls.paid_payment = create_test_payment(
            order=cls.order_paid,
            method=PaymentMethod.ONLINE,
            status=PaymentStatus.PAID,
            provider="mock",
            amount=Decimal("200.00"),
            currency_snapshot=get_base_currency(),
        )

    # Проверяем, что selector возвращает все оплаты
    # для manager/admin списка.
    def test_get_payments_for_manager_returns_all_payments(self):
        payments = get_payments_for_manager()

        self.assertEqual(
            list(payments),
            [
                self.paid_payment,
                self.cancelled_payment,
            ],
        )

    # Проверяем фильтр по статусу оплаты.
    def test_get_payments_for_manager_filters_by_status(self):
        payments = get_payments_for_manager(
            status=PaymentStatus.CANCELLED,
        )

        self.assertEqual(
            list(payments),
            [
                self.cancelled_payment,
            ],
        )

    # Проверяем фильтр по способу оплаты.
    def test_get_payments_for_manager_filters_by_method(self):
        payments = get_payments_for_manager(
            method=PaymentMethod.ONLINE,
        )

        self.assertEqual(
            list(payments),
            [
                self.paid_payment,
            ],
        )

    # Проверяем фильтр по payment provider.
    def test_get_payments_for_manager_filters_by_provider(self):
        payments = get_payments_for_manager(
            provider="mock",
        )

        self.assertEqual(
            list(payments),
            [
                self.paid_payment,
            ],
        )

    # При одинаковом времени создания pk задаёт устойчивый
    # порядок платежей между страницами списка менеджера.
    def test_get_payments_for_manager_has_stable_pagination_order(self):
        payments = get_payments_for_manager()

        self.assertEqual(
            payments.query.order_by,
            ("-created_at", "-pk"),
        )

    # По номеру заказа находим только связанный с ним платёж.
    def test_get_payments_for_manager_filters_by_order_id(self):
        payments = get_payments_for_manager(
            order_id=self.order_cancelled.pk,
        )

        self.assertEqual(
            list(payments),
            [self.cancelled_payment],
        )

    # По ID операции находим ровно соответствующий платёж.
    def test_get_payments_for_manager_filters_by_transaction_id(self):
        payments = get_payments_for_manager(
            transaction_id=self.cancelled_payment.transaction_id,
        )

        self.assertEqual(
            list(payments),
            [self.cancelled_payment],
        )

    # Ищем по email, сохранённому в заказе, без учёта регистра.
    def test_get_payments_for_manager_filters_by_customer_email(self):
        payments = get_payments_for_manager(
            customer_email="CANCELLED@TEST.COM",
        )

        self.assertEqual(
            list(payments),
            [self.cancelled_payment],
        )
