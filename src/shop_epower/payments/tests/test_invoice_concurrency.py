from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from django.core.exceptions import ValidationError
from django.db import close_old_connections, connections
from django.test import TransactionTestCase, override_settings

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.catalog.tests.helpers import create_test_product
from shop_epower.finance.services import create_personal_customer_account
from shop_epower.orders.models import OrderItem, OrderStatus
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.payments.models import Invoice, InvoiceStatus, PaymentMethod
from shop_epower.payments.services import create_invoice_for_order
from shop_epower.payments.tests.helpers import create_test_company_settings


@override_settings(LANGUAGE_CODE="en")
class TestsInvoiceConcurrency(TransactionTestCase):
    def setUp(self):
        self.user = create_test_user()
        self.account = create_personal_customer_account(
            user=self.user,
        )
        create_test_company_settings()
        product = create_test_product()

        self.orders = [
            create_test_order(
                user=self.user,
                customer_account=self.account,
                status=OrderStatus.PROCESSING,
                payment_method=PaymentMethod.INVOICE,
                total_price=Decimal("100.00"),
                currency_snapshot=self.account.currency,
            )
            for _ in range(2)
        ]

        for order in self.orders:
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=Decimal("50.00"),
                quantity=2,
                total_price=Decimal("100.00"),
                currency_snapshot=order.currency_snapshot,
            )

    def _create_concurrently(self, orders):
        start = Barrier(3)

        def create(order):
            close_old_connections()
            try:
                start.wait(timeout=10)

                invoice = create_invoice_for_order(order=order)
                return "created", invoice.pk
            except ValidationError as error:
                return "rejected", error.messages
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(create, order)
                for order in orders
            ]
            start.wait(timeout=10)

            return [
                future.result(timeout=30)
                for future in futures
            ]

    # Одному заказу одновременно выписывают два счёта.
    # Создаётся один ISSUED; второй запрос получает понятный отказ.
    def test_same_order_receives_only_one_issued_invoice(self):
        results = self._create_concurrently(
            [self.orders[0], self.orders[0]],
        )

        self.assertCountEqual(
            [status for status, _ in results],
            ["created", "rejected"],
        )
        self.assertEqual(
            [
                value
                for status, value in results
                if status == "rejected"
            ],
            [["An issued invoice already exists for this order."]],
        )

        invoice = Invoice.objects.get()

        self.assertEqual(invoice.order_id, self.orders[0].pk)
        self.assertEqual(invoice.status, InvoiceStatus.ISSUED)
        self.assertEqual(
            [
                value
                for status, value in results
                if status == "created"
            ],
            [invoice.pk],
        )

    # Разным заказам одновременно выписывают счета.
    # Оба запроса успешны; документы получают разные номера.
    def test_different_orders_receive_distinct_invoice_numbers(self):
        results = self._create_concurrently(self.orders)

        self.assertEqual(
            [status for status, _ in results],
            ["created", "created"],
        )

        invoices = list(
            Invoice.objects.filter(status=InvoiceStatus.ISSUED),
        )

        self.assertCountEqual(
            [invoice.order_id for invoice in invoices],
            [order.pk for order in self.orders],
        )
        self.assertCountEqual(
            [invoice.pk for invoice in invoices],
            [invoice_id for _, invoice_id in results],
        )
        self.assertEqual(
            len({invoice.invoice_number for invoice in invoices}),
            2,
        )
