from decimal import Decimal

from django.core import mail
from django.test import TestCase
from django.utils.translation import override

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.notifications.services import (
    send_order_created_notification_to_managers,
)
from shop_epower.orders.tests.helpers import create_test_order


class TestManagerOrderNotification(TestCase):

    # Проверяем, что менеджеры получают уведомление
    # после создания нового заказа.
    def test_send_order_created_notification_to_managers(self):
        manager1 = create_test_user(
            email="manager1@test.com",
            username="manager1",
            role="manager",
            is_staff=True,
        )

        manager2 = create_test_user(
            email="manager2@test.com",
            username="manager2",
            role="manager",
            is_staff=True,
        )

        client = create_test_user(
            email="client@test.com",
            username="client",
            role="client",
        )

        order = create_test_order(
            user=client,
            total_price=Decimal("321.00"),
        )

        with override("en"):
            send_order_created_notification_to_managers(order)

        self.assertEqual(len(mail.outbox), 1)

        email = mail.outbox[0]

        self.assertIn(manager1.email, email.to)
        self.assertIn(manager2.email, email.to)

        self.assertIn(
            f"Создан новый заказ №{order.id}",
            email.subject,
        )

        self.assertIn(
            "321,00",
            email.body,
        )

        self.assertIn(
            order.customer_email,
            email.body,
        )