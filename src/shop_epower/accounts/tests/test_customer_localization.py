from decimal import Decimal

from django.conf import settings
from django.contrib.messages import get_messages
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import (
    create_test_legal_profile,
    create_test_manager,
    create_test_user,
)
from shop_epower.finance.models import AccountTransactionActorType
from shop_epower.finance.services import (
    create_legal_customer_account,
    record_customer_deposit,
)
from shop_epower.orders.models import OrderStatus
from shop_epower.orders.tests.helpers import (
    create_test_order,
    create_test_order_item_change,
)


class TestsCustomerLocalization(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user(username="original-customer")
        cls.profile = create_test_legal_profile(user=cls.user)
        cls.account = create_legal_customer_account(legal_profile=cls.profile)
        cls.manager = create_test_manager()
        cls.order = create_test_order(
            user=cls.user,
            status=OrderStatus.PROCESSING,
            order_comment="Customer's original comment / Комментарий клиента",
        )
        create_test_order_item_change(order=cls.order, changed_by=cls.manager)

    def setUp(self):
        self.client.force_login(self.user)

    def test_profile_edit_default_russian_and_english_keep_customer_data(self):
        cases = (
            (None, "Профиль пользователя", "Телефон", "Профиль успешно обновлён."),
            ("en", "User profile", "Phone", "Profile updated successfully."),
        )
        for language, title, phone_label, success in cases:
            with self.subTest(language=language):
                if language is None:
                    self.client.cookies.pop(settings.LANGUAGE_COOKIE_NAME, None)
                else:
                    self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = self.client.get(reverse("accounts:profile_edit"))
                self.assertContains(response, f"<h2>{title}</h2>", html=True)
                self.assertEqual(response.context["user_form"].fields["phone"].label, phone_label)
                self.assertContains(response, self.user.username)
                self.assertContains(response, self.profile.company_name)

                response = self.client.post(
                    reverse("accounts:profile_edit"),
                    {
                        "username": self.user.username,
                        "email": self.user.email,
                        "first_name": "Original name",
                        "last_name": "Original surname",
                        "phone": "+375291234567",
                        "is_legal_entity": False,
                    },
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual([str(message) for message in get_messages(response.wsgi_request)], [success])
                self.user.refresh_from_db()
                self.profile.refresh_from_db()
                self.assertEqual(self.user.first_name, "Original name")
                self.assertEqual(self.user.phone, "+375291234567")
                self.assertEqual(self.profile.company_name, "Test Company")
                self.assertEqual(self.profile.tax_id, "123456789")

    def test_legal_profile_required_fields_are_localized_in_web_and_api(self):
        for language, error in (
            ("ru", "Это поле обязательно для юридического лица / ИП."),
            ("en", "This field is required for legal entity / sole proprietor."),
        ):
            with self.subTest(language=language):
                self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = self.client.post(
                    reverse("accounts:profile_edit"),
                    {"username": self.user.username, "email": self.user.email, "is_legal_entity": True},
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["legal_profile_form"].errors["company_name"], [error])

                api_client = APIClient()
                api_client.force_authenticate(self.user)
                api_client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = api_client.patch(
                    reverse("api-profile"),
                    {"legal_profile": {"is_legal_entity": True, "company_name": ""}},
                    format="json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data["legal_profile"]["company_name"], [error])

    def test_tax_identity_error_is_localized_without_changing_financial_identity(self):
        record_customer_deposit(
            account=self.account,
            amount=Decimal("10.00"),
            operation_key="localization:legal-identity:deposit",
            actor_type=AccountTransactionActorType.SYSTEM,
        )
        for language, error in (
            ("ru", "УНП / ИНН нельзя изменить после проведения финансовых операций."),
            ("en", "Legal tax ID cannot be changed after financial activity."),
        ):
            with self.subTest(language=language):
                self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = self.client.post(
                    reverse("accounts:profile_edit"),
                    {
                        "username": self.user.username,
                        "email": self.user.email,
                        "is_legal_entity": True,
                        "company_name": self.profile.company_name,
                        "tax_id": "987654321",
                        "legal_address": self.profile.legal_address,
                        "bank_name": self.profile.bank_name,
                        "bank_account": self.profile.bank_account,
                    },
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["legal_profile_form"].errors["tax_id"], [error])
                self.profile.refresh_from_db()
                self.account.refresh_from_db()
                self.assertEqual(self.profile.tax_id, "123456789")
                self.assertEqual(self.account.legal_tax_id_snapshot, "123456789")
                self.assertEqual(self.account.transactions.count(), 1)

    def test_customer_orders_localize_labels_and_preserve_order_content(self):
        for language, list_title, detail_title, updated in (
            ("ru", "Мои заказы", f"Заказ #{self.order.pk}", "Заказ обновлён"),
            ("en", "My Orders", f"Order #{self.order.pk}", "Order updated"),
        ):
            with self.subTest(language=language):
                self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = self.client.get(reverse("orders:list"))
                self.assertContains(response, list_title)
                self.assertContains(response, updated)
                self.assertEqual([order.pk for order in response.context["orders"]], [self.order.pk])

                response = self.client.get(reverse("orders:detail", args=[self.order.pk]))
                self.assertContains(response, detail_title)
                self.assertContains(response, updated)
                self.assertContains(response, escape(self.order.order_comment))
                self.assertTrue(response.context["has_item_changes"])
                self.assertEqual(response.context["order"].status, "processing")
                self.assertEqual(response.context["order"].currency_snapshot, self.order.currency_snapshot)
