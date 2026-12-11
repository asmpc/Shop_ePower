from decimal import Decimal

from django.core import mail
from django.test import TestCase
from django.utils.translation import get_language, override

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.notifications.services import send_order_created_email_to_customer
from shop_epower.orders.tests.helpers import create_test_order


class TestCustomerOrderEmail(TestCase):
    def test_send_order_created_email_to_customer(self):
        user = create_test_user(email="client@test.com", username="client", role="client")
        order = create_test_order(user=user, total_price=Decimal("123.45"))
        for language, subject, amount in (
            ("ru", f"Ваш заказ №{order.id} создан", "123,45"),
            ("en", f"Your Order #{order.id} has been created", "123.45"),
        ):
            with self.subTest(language=language), override("en" if language == "ru" else "ru"):
                previous_language = get_language()
                mail.outbox.clear()
                send_order_created_email_to_customer(order, language=language)
                self.assertEqual(get_language(), previous_language)
                self.assertEqual(len(mail.outbox), 1)
                email = mail.outbox[0]
                self.assertEqual(email.to, [order.customer_email])
                self.assertEqual(email.subject, subject)
                self.assertIn(amount, email.body)
                self.assertIn(order.customer_name, email.body)
                self.assertIn(order.currency_snapshot, email.body)
