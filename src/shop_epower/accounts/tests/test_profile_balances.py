from decimal import Decimal

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from shop_epower.accounts.tests.helpers import (
    create_test_legal_profile,
    create_test_manager,
    create_test_user,
)
from shop_epower.core.tests.helpers import normalized_html_text
from shop_epower.finance.models import CustomerAccount
from shop_epower.finance.services import (
    create_legal_customer_account,
    create_personal_customer_account,
)
from shop_epower.orders.services import assign_order_funds
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.payments.models import PaymentMethod
from shop_epower.payments.services import record_manual_order_payment


class TestsProfileBalances(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user()
        cls.account = create_personal_customer_account(
            user=cls.user,
        )
        cls.url = reverse("accounts:profile")

    def setUp(self):
        self.client.force_login(self.user)

    # Страница профиля получает финансовый счёт пользователя
    # вместе с рассчитанной назначенной предоплатой.
    def test_profile_receives_customer_account_balances(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        accounts = list(
            response.context["customer_accounts"]
        )

        self.assertEqual(len(accounts), 1)

        account = accounts[0]

        self.assertEqual(account.pk, self.account.pk)
        self.assertEqual(
            account.assigned_prepayment,
            Decimal("0.00"),
        )

    # Клиент видит на странице профиля доступные деньги,
    # назначенную предоплату и долг своего личного счёта.
    def test_profile_displays_personal_account_balances(self):
        manager = create_test_manager()
        order = create_test_order(
            user=self.user,
            customer_account=self.account,
            total_price=Decimal("100.00"),
        )

        record_manual_order_payment(
            order=order,
            amount=Decimal("100.00"),
            method=PaymentMethod.ON_RECEIPT,
            operation_key="balance:profile:receipt",
            created_by=manager,
        )
        assign_order_funds(
            order=order,
            amount=Decimal("60.00"),
            operation_key="balance:profile:assignment",
            created_by=manager,
        )

        currency = self.account.currency
        labels = (
            ("User profile", "Профиль пользователя"),
            ("Financial accounts", "Финансовые счета"),
            ("Personal account", "Личный счёт"),
            (
                f"Available funds: 40.00 {currency}",
                f"Свободные средства: 40,00 {currency}",
            ),
            (
                f"Assigned prepayment: 60.00 {currency}",
                f"Назначенная предоплата: 60,00 {currency}",
            ),
            (
                f"Outstanding debt: 0.00 {currency}",
                f"Долг по отгрузкам: 0,00 {currency}",
            ),
            ("Edit profile", "Редактировать профиль"),
        )
        edit_url = reverse("accounts:profile_edit")

        for language, index in (("ru", 1), ("en", 0)):
            with self.subTest(language=language):
                self.client.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ] = language

                response = self.client.get(self.url)

                self.assertEqual(response.status_code, 200)
                title = ("Profile", "Профиль")[index]
                self.assertContains(
                    response,
                    f"<title>{title}</title>",
                    html=True,
                )

                page_text = normalized_html_text(response.content)
                for pair in labels:
                    self.assertIn(pair[index], page_text)

                self.assertContains(response, self.user.username)
                self.assertContains(response, self.user.email)
                self.assertContains(response, f'href="{edit_url}"')

                accounts = list(response.context["customer_accounts"])
                self.assertEqual(len(accounts), 1)

                account = accounts[0]
                self.assertEqual(account.pk, self.account.pk)
                self.assertEqual(
                    account.available_balance,
                    Decimal("40.00"),
                )
                self.assertEqual(
                    account.assigned_prepayment,
                    Decimal("60.00"),
                )
                self.assertEqual(
                    account.debt_balance,
                    Decimal("0.00"),
                )

    # Имя пользователя в навбаре открывает профиль.
    # Из профиля доступен переход к редактированию данных.
    def test_profile_navigation_links_are_available(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.get(self.url)

        self.assertContains(
            response,
            f"""
            <a class="nav-link" href="{self.url}">
                {self.user.username}
            </a>
            """,
            html=True,
        )

        edit_url = reverse("accounts:profile_edit")

        self.assertContains(
            response,
            f"""
            <a href="{edit_url}" class="btn btn-outline-dark">
                Edit profile
            </a>
            """,
            html=True,
        )

    # Переданный в адресе ID другого пользователя
    # не меняет владельца показываемых финансовых счетов.
    def test_profile_ignores_another_user_id(self):
        other_user = create_test_user()
        create_personal_customer_account(
            user=other_user,
        )

        response = self.client.get(
            self.url,
            {
                "user_id": other_user.pk,
            },
        )

        self.assertEqual(response.status_code, 200)

        accounts = list(
            response.context["customer_accounts"]
        )

        self.assertEqual(
            [account.pk for account in accounts],
            [self.account.pk],
        )

    # Профиль пользователя без счетов показывает понятное сообщение.
    # Открытие страницы не создаёт финансовый счёт автоматически.
    def test_profile_without_accounts_shows_empty_state(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        user_without_account = create_test_user()
        self.client.force_login(user_without_account)

        account_count_before = CustomerAccount.objects.count()

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "No financial accounts yet.",
        )
        self.assertEqual(
            list(response.context["customer_accounts"]),
            [],
        )
        self.assertEqual(
            CustomerAccount.objects.count(),
            account_count_before,
        )

    # Личный и юридический счета показаны отдельно.
    # Для каждого счёта отображаются все три финансовых показателя.
    def test_profile_displays_personal_and_legal_accounts_separately(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        profile = create_test_legal_profile(
            user=self.user,
        )
        create_legal_customer_account(
            legal_profile=profile,
        )

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "Personal account",
            count=1,
        )
        self.assertContains(
            response,
            "Legal account",
            count=1,
        )
        self.assertContains(
            response,
            "Available funds:",
            count=2,
        )
        self.assertContains(
            response,
            "Assigned prepayment:",
            count=2,
        )
        self.assertContains(
            response,
            "Outstanding debt:",
            count=2,
        )
