from urllib.parse import urlencode

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from shop_epower.accounts.tests.helpers import (
    create_test_legal_profile,
    create_test_manager,
    create_test_user,
)
from shop_epower.finance.services import (
    create_legal_customer_account,
    create_personal_customer_account,
)
from shop_epower.orders.models import OrderStatus
from shop_epower.orders.tests.helpers import create_test_order


class TestsOrderAccountNavigation(TestCase):
    def setUp(self):
        self.manager = create_test_manager()
        self.user = create_test_user()
        self.personal_account = create_personal_customer_account(
            user=self.user,
        )
        profile = create_test_legal_profile(user=self.user)
        self.account = create_legal_customer_account(
            legal_profile=profile,
        )
        self.order = create_test_order(
            user=self.user,
            customer_account=self.account,
            is_legal_entity=True,
            status=OrderStatus.PROCESSING,
        )
        self.list_url = (
            reverse("orders:manager_order_list")
            + "?"
            + urlencode({"status": "processing", "page": 1})
        )
        self.order_url = (
            reverse("orders:manager_order_detail", kwargs={"pk": self.order.pk})
            + "?"
            + urlencode({"next": self.list_url, "payments_page": 1})
        )
        self.account_path = reverse(
            "finance:manager_account_detail",
            kwargs={"pk": self.account.pk},
        )
        self.account_url = (
            self.account_path + "?" + urlencode({"next": self.order_url})
        )
        self.client.force_login(self.manager)

    # Заказ открывает свой юридический счёт при наличии личного.
    # Возврат сохраняет страницу истории и фильтры исходного списка.
    @override_settings(LANGUAGE_CODE="en")
    def test_order_account_round_trip_preserves_context(self):
        response = self.client.get(self.order_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f"""
            <a href="{escape(self.account_url)}"
               class="btn btn-outline-primary btn-sm">
                Customer account
            </a>
            """,
            html=True,
        )

        account_response = self.client.get(self.account_url)

        self.assertEqual(account_response.status_code, 200)
        self.assertEqual(account_response.context["account"].pk, self.account.pk)
        self.assertEqual(
            account_response.context["back_url"],
            self.order_url,
        )
        self.assertContains(
            account_response,
            f"""
            <a href="{escape(self.order_url)}"
               class="btn btn-outline-secondary">
                Back to order
            </a>
            """,
            html=True,
        )

        returned_order = self.client.get(account_response.context["back_url"])

        self.assertEqual(returned_order.status_code, 200)
        self.assertEqual(
            returned_order.wsgi_request.get_full_path(),
            self.order_url,
        )
        self.assertEqual(returned_order.context["back_url"], self.list_url)

    # Внешний адрес, заказ другого счёта и слишком большой ID отклоняются.
    # Карточка сохраняет обычный возврат к списку счетов.
    @override_settings(LANGUAGE_CODE="en")
    def test_account_rejects_external_or_unrelated_order_return(self):
        other_order = create_test_order(
            user=self.user,
            customer_account=self.personal_account,
        )
        candidates = [
            "https://example.com" + self.order_url,
            "//example.com" + self.order_url,
            reverse(
                "orders:manager_order_detail",
                kwargs={"pk": other_order.pk},
            ),
            reverse(
                "orders:manager_order_detail",
                kwargs={"pk": 2**63},
            ),
        ]

        for candidate in candidates:
            with self.subTest(candidate=candidate):
                response = self.client.get(
                    self.account_path,
                    {"next": candidate},
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.context["back_url"],
                    reverse("finance:manager_account_list"),
                )
                self.assertContains(response, "Back to accounts")
                self.assertNotContains(response, "Back to order")
