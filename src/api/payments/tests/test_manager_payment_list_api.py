from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from shop_epower.accounts.models import Role
from shop_epower.accounts.tests.helpers import (
    create_test_user,
)
from shop_epower.orders.tests.helpers import (
    create_test_order,
)
from shop_epower.payments.tests.helpers import (
    create_test_payment,
)


class TestsManagerPaymentListAPI(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.manager = create_test_user(
            email="manager@test.com",
            username="manager",
            role=Role.MANAGER,
        )

        cls.admin = create_test_user(
            email="admin@test.com",
            username="admin",
            role=Role.ADMIN,
        )

        cls.customer = create_test_user(
            email="customer@test.com",
            username="customer",
            role=Role.CLIENT,
        )

        cls.order = create_test_order(
            user=cls.customer,
        )

        cls.payment = create_test_payment(
            order=cls.order,
        )

        cls.path = reverse(
            "api-payments:manager-payment-list",
        )

    def setUp(self):
        self.client = APIClient()

    # Менеджер и администратор могут получить список платежей.
    def test_staff_can_get_payment_list(self):
        for role, user in (("manager", self.manager), ("admin", self.admin)):
            with self.subTest(role=role):
                self.client.force_authenticate(user=user)

                response = self.client.get(
                    path=self.path,
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

                self.assertEqual(
                    len(response.data),
                    1,
                )

                self.assertEqual(
                    response.data[0]["id"],
                    self.payment.id,
                )

    # Клиент не может получить список платежей для управления
    def test_client_cannot_get_payment_list(self):
        self.client.force_authenticate(
            user=self.customer,
        )

        response = self.client.get(
            path=self.path,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # Неавторизованный пользователь не может получить список платежей
    def test_unauthorized_user_cannot_get_payment_list(self):
        response = self.client.get(
            path=self.path,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
