from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from django.core.exceptions import ValidationError
from django.db import close_old_connections, connections
from django.test import TransactionTestCase, override_settings

from shop_epower.accounts.tests.helpers import (
    create_test_manager,
    create_test_user,
)
from shop_epower.finance.models import (
    AccountTransactionActorType,
    AccountTransactionType,
)
from shop_epower.finance.services import (
    create_personal_customer_account,
    record_customer_deposit,
)
from shop_epower.orders.models import OrderFundAssignment, OrderStatus
from shop_epower.orders.services import assign_order_funds
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.payments.models import CustomerPayout, PayoutMethod
from shop_epower.payments.services import record_manual_account_payout


class TestsOrderFundAssignmentConcurrency(TransactionTestCase):
    def setUp(self):
        self.user = create_test_user()
        self.managers = [
            create_test_manager()
            for _ in range(2)
        ]
        self.account = create_personal_customer_account(
            user=self.user,
        )
        self.orders = [
            create_test_order(
                user=self.user,
                customer_account=self.account,
                status=OrderStatus.PROCESSING,
                total_price=Decimal("100.00"),
                currency_snapshot=self.account.currency,
            )
            for _ in range(2)
        ]
        self.deposit_transaction = record_customer_deposit(
            account=self.account,
            amount=Decimal("100.00"),
            operation_key="assignment:concurrent:deposit",
            actor_type=AccountTransactionActorType.SYSTEM,
        )

    # Два менеджера одновременно назначают по 80 из общих 100.
    # Проходит одно назначение; второе отклоняется без частичных записей.
    # На счёте остаётся 20, долг не возникает, источник используется один раз.
    @override_settings(LANGUAGE_CODE="en")
    def test_concurrent_assignments_cannot_spend_same_available_funds(self):
        start = Barrier(3)

        def assign(order, manager):
            close_old_connections()
            try:
                start.wait(timeout=10)

                assignment = assign_order_funds(
                    order=order,
                    amount=Decimal("80.00"),
                    operation_key=f"assignment:concurrent:{order.pk}",
                    created_by=manager,
                )
                return "assigned", assignment.pk
            except ValidationError as error:
                return "rejected", error.messages
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(assign, order, manager)
                for order, manager in zip(
                    self.orders,
                    self.managers,
                    strict=True,
                )
            ]
            start.wait(timeout=10)

            results = [
                future.result(timeout=30)
                for future in futures
            ]

        self.assertCountEqual(
            [status for status, _ in results],
            ["assigned", "rejected"],
        )
        self.assertEqual(
            [
                value
                for status, value in results
                if status == "rejected"
            ],
            [["Resulting available balance cannot be negative."]],
        )

        self.account.refresh_from_db()

        self.assertEqual(
            self.account.available_balance,
            Decimal("20.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("0.00"),
        )
        self.assertEqual(self.account.transactions.count(), 2)

        assignment = OrderFundAssignment.objects.get(
            order__in=self.orders,
        )

        self.assertEqual(
            [
                value
                for status, value in results
                if status == "assigned"
            ],
            [assignment.pk],
        )
        self.assertEqual(assignment.amount, Decimal("80.00"))
        self.assertEqual(
            assignment.account_transaction.operation_type,
            AccountTransactionType.FUNDS_ASSIGNMENT,
        )
        self.assertEqual(
            assignment.account_transaction.available_delta,
            Decimal("-80.00"),
        )

        source = assignment.sources.get()

        self.assertEqual(
            source.deposit_transaction_id,
            self.deposit_transaction.pk,
        )
        self.assertEqual(source.amount, Decimal("80.00"))

    # Одновременный повтор одного запроса возвращает одно назначение.
    # Списание и источник не дублируются: из 100 остаётся 20.
    def test_concurrent_duplicate_assignment_is_applied_once(self):
        start = Barrier(3)

        def assign():
            close_old_connections()
            try:
                start.wait(timeout=10)

                assignment = assign_order_funds(
                    order=self.orders[0],
                    amount=Decimal("80.00"),
                    operation_key="assignment:concurrent:duplicate",
                    created_by=self.managers[0],
                )
                return assignment.pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(assign)
            second = executor.submit(assign)

            start.wait(timeout=10)

            first_assignment_id = first.result(timeout=30)
            second_assignment_id = second.result(timeout=30)

        assignment = OrderFundAssignment.objects.get(
            order=self.orders[0],
        )

        self.assertEqual(first_assignment_id, assignment.pk)
        self.assertEqual(second_assignment_id, assignment.pk)
        self.assertEqual(assignment.amount, Decimal("80.00"))

        self.account.refresh_from_db()

        self.assertEqual(
            self.account.available_balance,
            Decimal("20.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("0.00"),
        )
        self.assertEqual(self.account.transactions.count(), 2)

        source = assignment.sources.get()

        self.assertEqual(
            source.deposit_transaction_id,
            self.deposit_transaction.pk,
        )
        self.assertEqual(source.amount, Decimal("80.00"))

    # Назначение заказу и возврат одновременно используют общий остаток.
    # Проходит только одна операция, вторая полностью отклоняется.
    # Остаток — 20; источник занят только успешной операцией на 80.
    @override_settings(LANGUAGE_CODE="en")
    def test_assignment_and_payout_cannot_spend_same_available_funds(self):
        start = Barrier(3)

        def spend(kind):
            close_old_connections()
            try:
                start.wait(timeout=10)

                if kind == "assignment":
                    movement = assign_order_funds(
                        order=self.orders[0],
                        amount=Decimal("80.00"),
                        operation_key="assignment:payout:concurrent:assignment",
                        created_by=self.managers[0],
                    )
                else:
                    movement = record_manual_account_payout(
                        account=self.account,
                        amount=Decimal("80.00"),
                        method=PayoutMethod.CASH,
                        operation_key="assignment:payout:concurrent:payout",
                        created_by=self.managers[1],
                        comment="Customer requested a partial payout.",
                    )

                return kind, movement.pk
            except ValidationError as error:
                return "rejected", error.messages
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(spend, "assignment")
            second = executor.submit(spend, "payout")

            start.wait(timeout=10)

            results = [
                first.result(timeout=30),
                second.result(timeout=30),
            ]

        self.assertEqual(
            [
                value
                for status, value in results
                if status == "rejected"
            ],
            [["Resulting available balance cannot be negative."]],
        )

        successful_results = [
            (status, value)
            for status, value in results
            if status != "rejected"
        ]
        self.assertEqual(len(successful_results), 1)

        kind, movement_id = successful_results[0]

        assignments = OrderFundAssignment.objects.filter(
            order__in=self.orders,
        )
        payouts = CustomerPayout.objects.filter(
            account_transaction__account=self.account,
        )

        if kind == "assignment":
            movement = assignments.get()
            self.assertFalse(payouts.exists())
        else:
            movement = payouts.get()
            self.assertFalse(assignments.exists())

        self.assertEqual(movement.pk, movement_id)
        self.assertEqual(movement.amount, Decimal("80.00"))

        source = movement.sources.get()

        self.assertEqual(
            source.deposit_transaction_id,
            self.deposit_transaction.pk,
        )
        self.assertEqual(source.amount, Decimal("80.00"))

        self.account.refresh_from_db()

        self.assertEqual(
            self.account.available_balance,
            Decimal("20.00"),
        )
        self.assertEqual(
            self.account.debt_balance,
            Decimal("0.00"),
        )
        self.assertEqual(self.account.transactions.count(), 2)
