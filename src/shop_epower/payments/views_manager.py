from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import (
    HttpResponse,
    HttpResponseForbidden,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext
from django.views import View
from django.views.generic import DetailView, ListView

from shop_epower.finance.models import CustomerAccount
from shop_epower.finance.navigation import (
    get_safe_manager_account_detail_url,
    get_safe_manager_account_return_url,
)
from shop_epower.finance.views_manager import (
    get_manager_account_detail_context,
)
from shop_epower.orders.models import Order
from shop_epower.orders.navigation import (
    get_safe_manager_order_return_url,
    redirect_to_manager_order_detail,
)
from shop_epower.orders.views_manager import get_manager_order_detail_context
from shop_epower.payments.forms import (
    ManualAccountPayoutForm,
    ManualPaymentReceiptForm,
    ManualReceiptCancellationForm,
)
from shop_epower.payments.models import (
    Invoice,
    Payment,
    PaymentProvider,
    PaymentStatus,
)
from shop_epower.payments.navigation import (
    get_safe_manager_payment_detail_url,
    get_safe_manager_payment_return_url,
)
from shop_epower.payments.selectors import (
    get_money_movements_for_staff,
)
from shop_epower.payments.services import (
    cancel_invoice,
    cancel_manual_order_payment,
    create_invoice_for_order,
    generate_invoice_pdf,
    record_manual_account_payment,
    record_manual_account_payout,
    record_manual_order_payment,
)


class ManagerPaymentListView(
    LoginRequiredMixin,
    ListView,
):
    model = Payment

    template_name = (
        "payments/manage/payment_list.html"
    )

    context_object_name = "payments"

    paginate_by = 20

    def get_queryset(self):
        user = self.request.user

        if user.role not in ["manager", "admin"]:
            raise PermissionDenied(gettext("Manager or admin access required."))

        status = self.request.GET.get("status", "").strip()
        method = self.request.GET.get("method", "").strip()
        provider = self.request.GET.get("provider", "").strip()
        order_id = self.request.GET.get("order_id", "").strip()
        account_id = self.request.GET.get("account_id", "").strip()
        transaction_id = self.request.GET.get("transaction_id", "").strip()
        customer_email = self.request.GET.get("customer_email", "").strip()

        if not (
                status
                or method
                or provider
                or order_id
                or account_id
                or transaction_id
                or customer_email
        ):
            return get_money_movements_for_staff()

        parsed_order_id = None
        parsed_account_id = None

        if order_id:
            try:
                parsed_order_id = int(order_id)
            except ValueError:
                return Payment.objects.none()

            if not 1 <= parsed_order_id <= 2 ** 63 - 1:
                return Payment.objects.none()

        if account_id:
            try:
                parsed_account_id = int(account_id)
            except ValueError:
                return Payment.objects.none()

            if not 1 <= parsed_account_id <= 2 ** 63 - 1:
                return Payment.objects.none()

        return get_money_movements_for_staff(
            status=status,
            method=method,
            provider=provider,
            order_id=parsed_order_id,
            account_id=parsed_account_id,
            transaction_id=transaction_id or None,
            customer_email=customer_email or None,
        )

    def get_context_data(
        self,
        **kwargs,
    ):
        context = super().get_context_data(
            **kwargs,
        )

        context["selected_status"] = (
            self.request.GET.get("status", "").strip()
        )

        context["selected_method"] = (
            self.request.GET.get("method", "").strip()
        )

        context["selected_provider"] = (
            self.request.GET.get("provider", "").strip()
        )

        context["selected_order_id"] = self.request.GET.get(
            "order_id",
            "",
        ).strip()

        context["selected_transaction_id"] = self.request.GET.get(
            "transaction_id",
            "",
        ).strip()

        context["selected_customer_email"] = self.request.GET.get(
            "customer_email",
            "",
        ).strip()

        context["selected_account_id"] = self.request.GET.get(
            "account_id",
            "",
        ).strip()

        context["account_return_url"] = (
            get_safe_manager_account_return_url(
                self.request.GET.get("next"),
            )
        )

        return context


class ManagerPaymentDetailView(
    LoginRequiredMixin,
    DetailView,
):
    model = Payment

    template_name = (
        "payments/manage/payment_detail.html"
    )

    context_object_name = "payment"

    def get_queryset(self):
        user = self.request.user

        if user.role not in [
            "manager",
            "admin",
        ]:
            raise PermissionDenied(gettext("Manager or admin access required."))

        return (
            Payment.objects
            .select_related(
                "order",
                "order__user",
                "deposit_transaction__account__user",
                "deposit_transaction__created_by",
            )
            .prefetch_related(
                "history",
                "history__changed_by",
            )
        )

    def get_context_data(
        self,
        **kwargs,
    ):
        context = super().get_context_data(
            **kwargs,
        )

        payment = self.object

        if payment.order_id is not None:
            context["customer_email"] = payment.order.customer_email
        else:
            context["customer_email"] = (
                payment.deposit_transaction.account.user.email
            )

        try:
            invoice = payment.invoice
        except Payment.invoice.RelatedObjectDoesNotExist:
            invoice = None

        context["invoice"] = invoice

        context["back_url"] = get_safe_manager_payment_return_url(
            self.request.GET.get("next"),
            payment=payment,
        )

        return context


class ManagerCancelReceiptView(LoginRequiredMixin, DetailView):
    model = Payment
    template_name = "payments/manage/receipt_cancellation_form.html"
    context_object_name = "payment"

    def get_queryset(self):
        if self.request.user.role not in ["manager", "admin"]:
            raise PermissionDenied(gettext("Manager or admin access required."))

        return (
            super()
            .get_queryset()
            .filter(
                provider=PaymentProvider.MANUAL,
                status__in=(
                    PaymentStatus.PAID,
                    PaymentStatus.CANCELLED,
                ),
                deposit_transaction__isnull=False,
            )
            .select_related("deposit_transaction__account__user")
        )

    def get_return_url(self):
        return get_safe_manager_payment_detail_url(
            self.request.POST.get(
                "next",
                self.request.GET.get("next"),
            ),
            payment=self.object,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "form" not in context:
            context["form"] = ManualReceiptCancellationForm(
                initial={
                    "operation_key": (
                        f"manual-receipt-cancellation:{uuid4()}"
                    ),
                },
            )

        context["customer_email"] = (
            self.object.deposit_transaction.account.user.email
        )
        context["return_url"] = self.get_return_url()

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = ManualReceiptCancellationForm(request.POST)

        if form.is_valid():
            try:
                cancel_manual_order_payment(
                    payment=self.object,
                    operation_key=form.cleaned_data["operation_key"],
                    created_by=request.user,
                    comment=form.cleaned_data["comment"],
                )
            except ValidationError as error:
                for message in error.messages:
                    form.add_error(None, message)
            else:
                messages.success(
                    request,
                    gettext("Receipt cancelled. The deposit has been reversed."),
                )

                return redirect(self.get_return_url())

        return self.render_to_response(
            self.get_context_data(form=form),
        )


class ManagerRecordReceiptView(
    LoginRequiredMixin,
    DetailView,
):
    model = Order

    template_name = "payments/manage/receipt_form.html"
    context_object_name = "order"

    def get_queryset(self):
        if self.request.user.role not in [
            "manager",
            "admin",
        ]:
            raise PermissionDenied(
                gettext("Manager or admin access required.")
            )

        return super().get_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "form" not in context:
            context["form"] = ManualPaymentReceiptForm(
                initial={
                    "operation_key": f"manual-receipt:{uuid4()}",
                },
            )

        context["return_url"] = get_safe_manager_order_return_url(
            self.request.POST.get(
                "next",
                self.request.GET.get("next"),
            ),
            payment_ids=self.object.payments.values_list(
                "pk",
                flat=True,
            ),
        )

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        form = ManualPaymentReceiptForm(
            request.POST,
            auto_id=f"id_order_{self.object.pk}_receipt_%s",
        )

        if form.is_valid():
            try:
                record_manual_order_payment(
                    order=self.object,
                    amount=form.cleaned_data["amount"],
                    method=form.cleaned_data["method"],
                    operation_key=form.cleaned_data["operation_key"],
                    created_by=request.user,
                    comment=form.cleaned_data["comment"],
                )
            except ValidationError as error:
                for message in error.messages:
                    form.add_error(None, message)
            else:
                messages.success(
                    request,
                    gettext("Receipt registered. Funds have not been assigned to the order."),
                )

                return redirect_to_manager_order_detail(
                    request=request,
                    order_id=self.object.pk,
                )

        order = get_object_or_404(
            Order.objects.select_related("user").prefetch_related("items"),
            pk=self.object.pk,
        )
        context = get_manager_order_detail_context(
            request=request,
            order=order,
            form=form,
            active_action="receipt",
        )

        return render(
            request,
            "orders/manage/order_detail.html",
            context,
        )


class ManagerRecordAccountReceiptView(
    LoginRequiredMixin,
    DetailView,
):
    model = CustomerAccount
    template_name = "payments/manage/account_receipt_form.html"
    context_object_name = "account"

    def get_queryset(self):
        if self.request.user.role not in ["manager", "admin"]:
            raise PermissionDenied(
                gettext("Manager or admin access required.")
            )

        return super().get_queryset().select_related("user")

    def get_return_url(self):
        return get_safe_manager_account_detail_url(
            self.request.POST.get(
                "next",
                self.request.GET.get("next"),
            ),
            account=self.object,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "form" not in context:
            context["form"] = ManualPaymentReceiptForm(
                initial={
                    "operation_key": f"manual-account-receipt:{uuid4()}",
                },
            )

        context["return_url"] = self.get_return_url()

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        form = ManualPaymentReceiptForm(
            request.POST,
            auto_id=f"id_account_{self.object.pk}_receipt_%s",
        )

        if form.is_valid():
            try:
                record_manual_account_payment(
                    account=self.object,
                    amount=form.cleaned_data["amount"],
                    method=form.cleaned_data["method"],
                    operation_key=form.cleaned_data["operation_key"],
                    created_by=request.user,
                    comment=form.cleaned_data["comment"],
                )
            except ValidationError as error:
                for message in error.messages:
                    form.add_error(None, message)
            else:
                messages.success(
                    request,
                    gettext("Receipt registered. Funds are available for assignment."),
                )

                return redirect(self.get_return_url())

        context = get_manager_account_detail_context(
            request=request,
            account=self.object,
            form=form,
            active_action="receipt",
            return_url=self.get_return_url(),
        )

        return render(
            request,
            "finance/manage/account_detail.html",
            context,
        )


class ManagerRecordAccountPayoutView(
    LoginRequiredMixin,
    DetailView,
):
    model = CustomerAccount
    template_name = "payments/manage/account_payout_form.html"
    context_object_name = "account"

    def get_queryset(self):
        if self.request.user.role not in ["manager", "admin"]:
            raise PermissionDenied(
                gettext("Manager or admin access required.")
            )

        return super().get_queryset().select_related("user")

    def get_return_url(self):
        return get_safe_manager_account_detail_url(
            self.request.POST.get(
                "next",
                self.request.GET.get("next"),
            ),
            account=self.object,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if "form" not in context:
            context["form"] = ManualAccountPayoutForm(
                initial={
                    "operation_key": f"manual-account-payout:{uuid4()}",
                },
            )

        context["return_url"] = self.get_return_url()

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        form = ManualAccountPayoutForm(
            request.POST,
            auto_id=f"id_account_{self.object.pk}_payout_%s",
        )

        if form.is_valid():
            try:
                record_manual_account_payout(
                    account=self.object,
                    amount=form.cleaned_data["amount"],
                    method=form.cleaned_data["method"],
                    operation_key=form.cleaned_data["operation_key"],
                    created_by=request.user,
                    comment=form.cleaned_data["comment"],
                )
            except ValidationError as error:
                for message in error.messages:
                    form.add_error(None, message)
            else:
                messages.success(
                    request,
                    gettext("Payout registered. Available funds have been reduced."),
                )

                return redirect(self.get_return_url())

        context = get_manager_account_detail_context(
            request=request,
            account=self.object,
            form=form,
            active_action="payout",
            return_url=self.get_return_url(),
        )

        return render(
            request,
            "finance/manage/account_detail.html",
            context,
        )


class ManagerGenerateInvoiceView(
    LoginRequiredMixin,
    View,
):
    def dispatch(self, request, *args, **kwargs):
        if request.user.role not in [
            "manager",
            "admin",
        ]:
            return HttpResponseForbidden()

        return super().dispatch(
            request,
            *args,
            **kwargs,
        )

    def post(self, request, *args, **kwargs):
        order = get_object_or_404(
            Order,
            pk=self.kwargs["pk"],
        )

        try:
            create_invoice_for_order(
                order=order,
            )

            messages.success(
                request,
                gettext("Invoice created."),
            )

        except ValidationError as error:
            messages.error(
                request,
                error.message,
            )

        return redirect_to_manager_order_detail(
            request=request,
            order_id=order.pk,
        )


class ManagerCancelInvoiceView(
    LoginRequiredMixin,
    View,
):
    def dispatch(self, request, *args, **kwargs):
        if request.user.role not in ["manager", "admin"]:
            return HttpResponseForbidden()

        return super().dispatch(
            request,
            *args,
            **kwargs,
        )

    def post(self, request, *args, **kwargs):
        invoice = get_object_or_404(
            Invoice,
            pk=self.kwargs["pk"],
        )

        try:
            cancel_invoice(
                invoice=invoice,
                cancelled_by=request.user,
                comment=request.POST.get(
                    "cancel_comment",
                    "",
                ),
            )

            messages.success(
                request,
                gettext("Invoice cancelled."),
            )

        except ValidationError as error:
            messages.error(
                request,
                error.message,
            )

        return redirect_to_manager_order_detail(
            request=request,
            order_id=invoice.order_id,
        )


class ManagerInvoicePdfView(
    LoginRequiredMixin,
    View,
):
    def dispatch(self, request, *args, **kwargs):
        if request.user.role not in [
            "manager",
            "admin",
        ]:
            return HttpResponseForbidden()

        return super().dispatch(
            request,
            *args,
            **kwargs,
        )

    def get(self, request, *args, **kwargs):
        invoice = get_object_or_404(
            Invoice.objects
            .select_related(
                "order",
                "payment",
            )
            .prefetch_related(
                "order__items",
            ),
            pk=self.kwargs["pk"],
        )

        pdf = generate_invoice_pdf(
            invoice=invoice,
        )

        response = HttpResponse(
            pdf,
            content_type="application/pdf",
        )

        response["Content-Disposition"] = (
            f'attachment; filename="{invoice.invoice_number}.pdf"'
        )

        return response