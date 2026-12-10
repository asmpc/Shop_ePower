from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from django.db import close_old_connections, connections
from django.test import TransactionTestCase, override_settings

from shop_epower.accounts.tests.helpers import (
    create_test_manager,
    create_test_user,
)
from shop_epower.catalog.tests.helpers import create_test_product
from shop_epower.finance.models import (
    AccountTransactionActorType,
    AccountTransactionType,
)
from shop_epower.finance.services import (
    create_personal_customer_account,
    record_customer_deposit,
)
from shop_epower.orders.models import OrderItem, OrderStatus
from shop_epower.orders.services import (
    assign_order_funds,
    cancel_order_fund_assignment,
    complete_order_shipment,
)
from shop_epower.orders.tests.helpers import create_test_order


class TestsOrderShipmentConcurrency(TransactionTestCase):
    def setUp(self):
        self.user = create_test_user()
        self.managers = [
            create_test_manager()
            for _ in range(2)
        ]
        self.account = create_personal_customer_account(
            user=self.user,
        )
        self.order = create_test_order(
            user=self.user,
            customer_account=self.account,
            status=OrderStatus.PROCESSING,
            total_price=Decimal("100.00"),
            currency_snapshot=self.account.currency,
        )

        product = create_test_product()
        self.order_item = OrderItem.objects.create(
            order=self.order,
            product=product,
            product_name=product.name,
            unit_price=Decimal("50.00"),
            quantity=2,
            total_price=Decimal("100.00"),
            currency_snapshot=self.order.currency_snapshot,
        )

        record_customer_deposit(
            account=self.account,
            amount=Decimal("100.00"),
            operation_key="shipment:concurrent:deposit",
            actor_type=AccountTransactionActorType.SYSTEM,
        )
        self.assignment = assign_order_funds(
            order=self.order,
            amount=Decimal("60.00"),
            operation_key="shipment:concurrent:assignment",
            created_by=self.managers[0],
        )

    # Два менеджера одновременно завершают один заказ.
    # Возвращается одна отгрузка с одним снимком позиции.
    # Долг начисляется один раз, предоплата применяется один раз.
    def test_concurrent_completion_records_shipment_once(self):
        start = Barrier(3)

        def ship(manager):
            close_old_connections()
            try:
                start.wait(timeout=10)

                shipment = complete_order_shipment(
                    order=self.order,
                    created_by=manager,
                )
                return shipment.pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(ship, self.managers[0])
            second = executor.submit(ship, self.managers[1])

            start.wait(timeout=10)

            shipment_ids = [
                first.result(timeout=30),
                second.result(timeout=30),
            ]

        shipment = self.order.shipments.get()

        self.assertEqual(
            shipment_ids,
            [shipment.pk, shipment.pk],
        )
        self.assertEqual(
            shipment.total_amount,
            Decimal("100.00"),
        )
        self.assertEqual(shipment.items.count(), 1)

        shipment_item = shipment.items.get()
        self.assertEqual(
            shipment_item.order_item_id,
            self.order_item.pk,
        )
        self.assertEqual(shipment_item.quantity, 2)

        application = shipment.fund_applications.get()

        self.assertEqual(
            application.assignment_id,
            self.assignment.pk,
        )
        self.assertEqual(application.amount, Decimal("60.00"))
        self.assertEqual(
            shipment.debt_transaction.debt_delta,
            Decimal("100.00"),
        )
        self.assertEqual(
            application.account_transaction.debt_delta,
            Decimal("-60.00"),
        )
        self.assertEqual(
            application.account_transaction.available_delta,
            Decimal("0.00"),
        )

        self.order.refresh_from_db()
        self.account.refresh_from_db()

        self.assertEqual(self.order.status, OrderStatus.COMPLETED)
        self.assertEqual(
            self.account.available_balance,
            Decimal("40.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("40.00"),
        )
        self.assertCountEqual(
            self.account.transactions.values_list(
                "operation_type",
                flat=True,
            ),
            [
                AccountTransactionType.DEPOSIT,
                AccountTransactionType.FUNDS_ASSIGNMENT,
                AccountTransactionType.DEBT_INCREASE,
                AccountTransactionType.FUNDS_APPLICATION,
            ],
        )

    # Отгрузка и отмена назначения запускаются одновременно.
    # При любом порядке заказ завершён, назначение отменено,
    # доступные средства и долг равны 100; история сохраняется.
    def test_concurrent_shipment_and_assignment_cancellation_preserve_balances(self):
        start = Barrier(3)
        comment = "Funds were assigned to the wrong order."
        source_id = self.assignment.sources.get().pk

        def perform(action):
            close_old_connections()
            try:
                start.wait(timeout=10)

                if action == "shipment":
                    shipment = complete_order_shipment(
                        order=self.order,
                        created_by=self.managers[0],
                    )
                    return shipment.pk

                reversal = cancel_order_fund_assignment(
                    assignment=self.assignment,
                    operation_key="shipment:concurrent:cancel-assignment",
                    created_by=self.managers[1],
                    comment=comment,
                )
                return reversal.pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            shipment_future = executor.submit(perform, "shipment")
            cancellation_future = executor.submit(perform, "cancellation")

            start.wait(timeout=10)

            shipment_id = shipment_future.result(timeout=30)
            reversal_id = cancellation_future.result(timeout=30)

        self.order.refresh_from_db()
        self.account.refresh_from_db()

        self.assertEqual(self.order.status, OrderStatus.COMPLETED)
        self.assertEqual(
            self.account.available_balance,
            Decimal("100.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("100.00"),
        )

        shipment = self.order.shipments.get()
        self.assertEqual(shipment.pk, shipment_id)
        self.assertEqual(shipment.items.count(), 1)
        self.assertEqual(
            shipment.debt_transaction.debt_delta,
            Decimal("100.00"),
        )

        reversal = self.account.transactions.get(
            reversal_of_id=self.assignment.account_transaction_id,
        )
        self.assertEqual(reversal.pk, reversal_id)
        self.assertEqual(
            reversal.operation_type,
            AccountTransactionType.REVERSAL,
        )
        self.assertEqual(reversal.available_delta, Decimal("60.00"))
        self.assertEqual(reversal.debt_delta, Decimal("0.00"))
        self.assertEqual(reversal.comment, comment)
        self.assertEqual(
            reversal.created_by_id,
            self.managers[1].pk,
        )

        self.assertFalse(
            self.order.fund_assignments.filter(
                account_transaction__reversal__isnull=True,
            ).exists()
        )
        self.assertEqual(self.assignment.sources.get().pk, source_id)

        applications = shipment.fund_applications.all()
        application_count = applications.count()

        self.assertIn(application_count, [0, 1])
        self.assertFalse(
            applications.filter(
                account_transaction__reversal__isnull=True,
            ).exists()
        )
        self.assertEqual(
            self.account.transactions.count(),
            4 + 2 * application_count,
        )

    # Отгрузка и назначение оставшихся 40 запускаются одновременно.
    # При любом порядке применяются прежние 60 и новые 40.
    # Заказ завершён; доступные средства и долг равны нулю.
    @override_settings(LANGUAGE_CODE="en")
    def test_concurrent_shipment_and_assignment_settle_order_once(self):
        start = Barrier(3)

        def perform(action):
            close_old_connections()
            try:
                start.wait(timeout=10)

                if action == "shipment":
                    shipment = complete_order_shipment(
                        order=self.order,
                        created_by=self.managers[0],
                    )
                    return shipment.pk

                assignment = assign_order_funds(
                    order=self.order,
                    amount=Decimal("40.00"),
                    operation_key="shipment:concurrent:additional-assignment",
                    created_by=self.managers[1],
                )
                return assignment.pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            shipment_future = executor.submit(perform, "shipment")
            assignment_future = executor.submit(perform, "assignment")

            start.wait(timeout=10)

            shipment_id = shipment_future.result(timeout=30)
            assignment_id = assignment_future.result(timeout=30)

        self.order.refresh_from_db()
        self.account.refresh_from_db()

        self.assertEqual(self.order.status, OrderStatus.COMPLETED)
        self.assertEqual(
            self.account.available_balance,
            Decimal("0.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("0.00"),
        )

        shipment = self.order.shipments.get()

        self.assertEqual(shipment.pk, shipment_id)
        self.assertEqual(shipment.items.count(), 1)
        self.assertEqual(
            shipment.debt_transaction.debt_delta,
            Decimal("100.00"),
        )
        self.assertCountEqual(
            self.order.fund_assignments.values_list(
                "pk",
                "amount",
            ),
            [
                (self.assignment.pk, Decimal("60.00")),
                (assignment_id, Decimal("40.00")),
            ],
        )
        self.assertCountEqual(
            shipment.fund_applications.values_list(
                "assignment_id",
                "amount",
            ),
            [
                (self.assignment.pk, Decimal("60.00")),
                (assignment_id, Decimal("40.00")),
            ],
        )
        self.assertCountEqual(
            self.account.transactions.values_list(
                "operation_type",
                flat=True,
            ),
            [
                AccountTransactionType.DEPOSIT,
                AccountTransactionType.FUNDS_ASSIGNMENT,
                AccountTransactionType.FUNDS_ASSIGNMENT,
                AccountTransactionType.DEBT_INCREASE,
                AccountTransactionType.FUNDS_APPLICATION,
                AccountTransactionType.FUNDS_APPLICATION,
            ],
        )
