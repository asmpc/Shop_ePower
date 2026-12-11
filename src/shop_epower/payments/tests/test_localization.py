from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import (
    create_test_manager,
    create_test_user,
)
from shop_epower.finance.services import create_personal_customer_account
from shop_epower.payments.forms import ManualAccountPayoutForm, ManualPaymentReceiptForm
from shop_epower.payments.models import (
    Payment,
    PaymentHistory,
    PaymentMethod,
    PaymentStatus,
    PayoutMethod,
)
from shop_epower.payments.services import (
    record_manual_account_payment,
    record_manual_account_payout,
)


class TestsFinanceAndPaymentLocalization(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = create_test_user(email="money-language@example.com")
        cls.manager = create_test_manager()
        cls.superuser = create_test_user(is_staff=True, is_superuser=True)
        cls.account = create_personal_customer_account(user=cls.customer)
        cls.comment = "Customer text / Текст клиента"
        cls.receipt = record_manual_account_payment(
            account=cls.account,
            amount=Decimal("100.00"),
            method=PaymentMethod.ON_RECEIPT,
            operation_key="money-language-receipt",
            created_by=cls.manager,
            comment=cls.comment,
        )
        cls.history = PaymentHistory.objects.create(
            payment=cls.receipt,
            old_status="pending",
            new_status=PaymentStatus.PAID,
            comment=cls.comment,
        )
        record_manual_account_payout(
            account=cls.account,
            amount=Decimal("20.00"),
            method=PayoutMethod.CASH,
            operation_key="money-language-payout",
            created_by=cls.manager,
            comment=cls.comment,
        )

    def test_staff_money_pages_follow_selected_language(self):
        self.client.force_login(self.manager)
        pages = (
            ("finance:manager_account_list", [], {"account_id": self.account.pk}, "Customer accounts", "Финансовые счета"),
            ("finance:manager_account_detail", [self.account.pk], {}, "Assigned prepayment", "Назначенная предоплата"),
            ("finance:manager_transaction_list", [], {"operation_key": "money-language-receipt"}, "Financial transactions", "Финансовые операции"),
            ("payments:manager_payment_list", [], {"account_id": self.account.pk}, "Payout #", "Возврат средств #"),
            ("payments:manager_payment_detail", [self.receipt.pk], {}, "Payment information", "Сведения о платеже"),
            ("payments:manager_record_account_receipt", [self.account.pk], {}, "Receipt details", "Сведения о поступлении"),
            ("payments:manager_record_account_payout", [self.account.pk], {}, "Payout details", "Сведения о возврате средств"),
            ("payments:manager_cancel_receipt", [self.receipt.pk], {}, "Cancellation details", "Сведения об отмене"),
        )
        for language in ("ru", "en"):
            self.client.cookies["django_language"] = language
            for name, args, query, english, russian in pages:
                with self.subTest(language=language, page=name):
                    response = self.client.get(reverse(name, args=args), query)
                    self.assertContains(response, russian if language == "ru" else english)
                    self.assertContains(response, self.customer.email)
                    self.assertEqual(response.headers["Content-Language"], language)
            detail = self.client.get(reverse("payments:manager_payment_detail", args=[self.receipt.pk]))
            self.assertContains(detail, self.comment)
            self.assertContains(detail, "ОЖИДАЕТ ОПЛАТЫ" if language == "ru" else "PENDING")

    def test_lazy_forms_and_archived_status_labels_keep_identifiers(self):
        receipt_form = ManualPaymentReceiptForm()
        payout_form = ManualAccountPayoutForm()
        for language, amount_label, method_label, pending, paid in (
            ("ru", "Полученная сумма", "Способ возврата средств", "Ожидает оплаты", "Оплачено"),
            ("en", "Amount received", "Payout method", "Pending", "Paid"),
        ):
            with self.subTest(language=language), override(language):
                self.assertEqual(str(receipt_form.fields["amount"].label), amount_label)
                self.assertEqual(str(payout_form.fields["method"].label), method_label)
                self.assertEqual(self.history.get_old_status_display(), pending)
                self.assertEqual(self.history.get_new_status_display(), paid)
                self.assertEqual(Payment(status="pending").get_status_display(), pending)
                self.assertEqual(PaymentStatus.values, ["paid", "cancelled"])
                self.assertEqual([value for value, label in payout_form.fields["method"].choices], ["cash", "bank_transfer"])
                self.assertIn('value="on_receipt"', receipt_form.as_p())
                self.assertIn('value="invoice"', receipt_form.as_p())

    def test_language_change_keeps_receipt_idempotency_and_localizes_errors(self):
        for language, message in (
            ("ru", "Ключ операции уже использован для операции с другими данными."),
            ("en", "Operation key is already used for different transaction data."),
        ):
            with self.subTest(language=language), override(language):
                replay = record_manual_account_payment(
                    account=self.account,
                    amount=Decimal("100.00"),
                    method=PaymentMethod.ON_RECEIPT,
                    operation_key="money-language-receipt",
                    created_by=self.manager,
                    comment=self.comment,
                )
                self.assertEqual(replay.pk, self.receipt.pk)
                with self.assertRaises(ValidationError) as error:
                    record_manual_account_payment(
                        account=self.account,
                        amount=Decimal("101.00"),
                        method=PaymentMethod.ON_RECEIPT,
                        operation_key="money-language-receipt",
                        created_by=self.manager,
                        comment=self.comment,
                    )
                self.assertEqual(error.exception.messages, [message])
        self.account.refresh_from_db()
        self.assertEqual(self.account.available_balance, Decimal("80.00"))
        self.assertEqual(Payment.objects.count(), 1)
        self.assertEqual(self.account.transactions.count(), 2)

    def test_api_receipt_cancellation_errors_follow_language(self):
        api = APIClient()
        api.force_authenticate(self.manager)
        url = reverse("api-payments:manager-cancel-receipt", args=[self.receipt.pk])
        for language, message in (
            ("ru", "Зачисленные средства по платежу уже использованы для возврата средств."),
            ("en", "Payment deposit has already been used for a payout."),
        ):
            with self.subTest(language=language):
                api.cookies["django_language"] = language
                response = api.post(url, {
                    "comment": self.comment,
                    "operation_key": "money-language-cancellation",
                })
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {"detail": message})
        self.receipt.refresh_from_db()
        self.account.refresh_from_db()
        self.assertEqual(self.receipt.status, "paid")
        self.assertEqual(self.account.available_balance, Decimal("80.00"))

    def test_admin_financial_labels_follow_language(self):
        self.client.force_login(self.superuser)
        pages = (
            ("admin:finance_customeraccount_changelist", [], "Available balance", "Свободные средства"),
            ("admin:finance_customeraccount_change", [self.account.pk], "Available balance", "Свободные средства"),
            ("admin:payments_payment_changelist", [], "Method", "Способ"),
            ("admin:payments_payment_change", [self.receipt.pk], "Method", "Способ"),
        )
        for language in ("ru", "en"):
            self.client.cookies["django_language"] = language
            for name, args, english, russian in pages:
                with self.subTest(language=language, page=name):
                    response = self.client.get(reverse(name, args=args))
                    self.assertContains(response, russian if language == "ru" else english)
