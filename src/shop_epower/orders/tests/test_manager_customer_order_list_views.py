from urllib.parse import urlencode

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from shop_epower.accounts.tests.helpers import (
    create_test_manager,
    create_test_user,
)
from shop_epower.finance.services import create_personal_customer_account
from shop_epower.orders.models import OrderStatus
from shop_epower.orders.tests.helpers import create_test_order
from shop_epower.payments.models import PaymentMethod


class TestsManagerCustomerOrderListViews(TestCase):
    def setUp(self):
        self.manager = create_test_manager()
        self.user = create_test_user()
        self.account = create_personal_customer_account(user=self.user)

        self.customer_orders = [
            create_test_order(
                user=self.user,
                customer_account=self.account,
                status=status,
            )
            for status in (
                OrderStatus.NEW,
                OrderStatus.PROCESSING,
                OrderStatus.COMPLETED,
                OrderStatus.CANCELLED,
            )
        ]

        self.other_user = create_test_user()
        self.other_account = create_personal_customer_account(
            user=self.other_user,
        )
        self.other_order = create_test_order(
            user=self.other_user,
            customer_account=self.other_account,
        )

        self.account_list_url = (
            reverse("finance:manager_account_list")
            + "?"
            + urlencode(
                {
                    "q": self.user.email,
                    "account_id": self.account.pk,
                    "account_type": self.account.account_type,
                    "status": self.account.status,
                    "page": 1,
                },
            )
        )
        self.account_url = (
            reverse(
                "finance:manager_account_detail",
                kwargs={"pk": self.account.pk},
            )
            + "?"
            + urlencode({"next": self.account_list_url})
        )

        self.url = reverse("orders:manager_order_list")
        self.client.force_login(self.manager)

    # Режим All показывает заказы выбранного клиента во всех статусах.
    # Заказ другого клиента исключён.
    # Форма фильтра отражает выбранный режим All.
    @override_settings(LANGUAGE_CODE="en")
    def test_shows_only_customer_orders_in_all_statuses(self):
        response = self.client.get(
            self.url,
            {
                "customer_id": self.user.pk,
                "status": "all",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            response.context["orders"],
            self.customer_orders,
        )
        self.assertContains(
            response,
            '<option value="all" selected>All</option>',
            html=True,
        )

    # Форма смены статуса сохраняет выбранного клиента и адрес счёта.
    # Скрытые поля отправляются браузером вместе с новым статусом,
    # поэтому Apply не теряет фильтр клиента и обратный переход.
    def test_status_form_preserves_customer_and_account_return(self):
        response = self.client.get(
            self.url,
            {
                "customer_id": self.user.pk,
                "status": "all",
                "next": self.account_url,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            (
                '<input type="hidden" name="customer_id" '
                f'value="{self.user.pk}">'
            ),
            html=True,
        )
        self.assertContains(
            response,
            (
                '<input type="hidden" name="next" '
                f'value="{escape(self.account_url)}">'
            ),
            html=True,
        )

    # Reset сбрасывает статус и страницу, сохраняя выбранного клиента.
    # После сброса доступны все его заказы и возврат в исходный счёт.
    @override_settings(LANGUAGE_CODE="en")
    def test_reset_preserves_customer_and_account_return(self):
        reset_url = (
            self.url
            + "?"
            + urlencode(
                {
                    "customer_id": self.user.pk,
                    "status": "all",
                    "next": self.account_url,
                },
            )
        )

        response = self.client.get(
            self.url,
            {
                "customer_id": self.user.pk,
                "status": OrderStatus.COMPLETED,
                "next": self.account_url,
                "page": 1,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f"""
            <a href="{escape(reset_url)}" class="btn btn-outline-secondary">
                Reset
            </a>
            """,
            html=True,
        )

        reset_response = self.client.get(reset_url)

        self.assertEqual(reset_response.status_code, 200)
        self.assertCountEqual(
            reset_response.context["orders"],
            self.customer_orders,
        )
        self.assertContains(
            reset_response,
            f'href="{escape(self.account_url)}"',
        )

    # На двух страницах показаны только заказы выбранного клиента.
    # Переход в карточку и обратно сохраняет страницу, статус и клиента.
    # Ссылка возврата в финансовый счёт также остаётся доступной.
    @override_settings(LANGUAGE_CODE="en")
    def test_pagination_and_order_detail_preserve_account_context(self):
        for _ in range(17):
            create_test_order(
                user=self.user,
                customer_account=self.account,
            )

        parameters = {
            "customer_id": self.user.pk,
            "status": "all",
            "next": self.account_url,
        }
        second_page_query = "?" + urlencode(
            {
                **parameters,
                "page": 2,
            },
        )
        second_page_url = self.url + second_page_query

        first_response = self.client.get(self.url, parameters)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(
            first_response.context["page_obj"].paginator.count,
            21,
        )
        self.assertContains(
            first_response,
            f'href="{escape(second_page_query)}"',
        )

        second_response = self.client.get(second_page_url)

        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(
            second_response.context["page_obj"].number,
            2,
        )
        self.assertCountEqual(
            second_response.context["orders"],
            [self.customer_orders[0]],
        )
        self.assertContains(
            second_response,
            f'href="{escape(self.account_url)}"',
        )

        detail_url = (
            reverse(
                "orders:manager_order_detail",
                args=[self.customer_orders[0].pk],
            )
            + "?"
            + urlencode({"next": second_page_url}, safe="/")
        )

        self.assertContains(
            second_response,
            f'href="{escape(detail_url)}"',
        )

        detail_response = self.client.get(detail_url)

        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(
            detail_response.context["back_url"],
            second_page_url,
        )
        self.assertContains(
            detail_response,
            f'href="{escape(second_page_url)}"',
        )

    # Счётчик ожидающих Invoice учитывает только выбранного клиента.
    # Считаются его NEW и PROCESSING; завершённые, отменённые
    # и чужие заказы исключены. Выбранный статус списка счётчик не меняет.
    def test_waiting_invoice_count_is_scoped_to_customer(self):
        for order in self.customer_orders + [self.other_order]:
            order.payment_method = PaymentMethod.INVOICE
            order.save(update_fields=["payment_method"])

        for status in ("all", OrderStatus.COMPLETED):
            with self.subTest(status=status):
                response = self.client.get(
                    self.url,
                    {
                        "customer_id": self.user.pk,
                        "status": status,
                    },
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.context["waiting_invoices_count"],
                    2,
                )
