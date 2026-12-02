from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.payments.permissions import IsManagerOrAdmin
from api.payments.serializers import (
    InvoiceDetailSerializer,
    ManagerCustomerPayoutSerializer,
    ManagerInvoiceDetailSerializer,
    ManagerPaymentDetailSerializer,
    ManagerPaymentListSerializer,
    ManualAccountPayoutSerializer,
    ManualPaymentReceiptSerializer,
    ManualReceiptCancellationSerializer,
    PaymentDetailSerializer,
    PaymentHistorySerializer,
    PaymentListSerializer,
)
from shop_epower.finance.models import CustomerAccount
from shop_epower.orders.models import Order
from shop_epower.payments.models import (
    Invoice,
    Payment,
    PaymentProvider,
    PaymentStatus,
)
from shop_epower.payments.selectors.invoice import (
    get_invoice_by_id_for_user,
)
from shop_epower.payments.selectors.payment import (
    get_payment_for_user,
    get_payment_history,
    get_payment_history_for_user,
    get_payments_for_manager,
    get_payments_for_user,
)
from shop_epower.payments.services import (
    build_invoice_pdf_response,
    cancel_invoice,
    cancel_manual_order_payment,
    create_invoice_for_order,
    record_manual_account_payment,
    record_manual_account_payout,
    record_manual_order_payment,
)


class ClientPaymentListAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
    ]

    def get(self, request):

        payments = get_payments_for_user(
            request.user,
        )

        serializer = PaymentListSerializer(
            payments,
            many=True,
        )

        return Response(
            serializer.data,
        )


class ClientPaymentDetailAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
    ]

    def get(
        self,
        request,
        payment_id,
    ):

        payment = get_payment_for_user(
            payment_id=payment_id,
            user=request.user,
        )

        serializer = PaymentDetailSerializer(
            payment,
        )

        return Response(
            serializer.data,
        )

class ClientPaymentHistoryAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
    ]

    def get(
        self,
        request,
        payment_id,
    ):

        history = get_payment_history_for_user(
            payment_id=payment_id,
            user=request.user,
        )

        serializer = PaymentHistorySerializer(
            history,
            many=True,
        )

        return Response(
            serializer.data,
        )

class ClientInvoiceDetailAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
    ]

    def get(self, request, invoice_id):
        invoice = get_invoice_by_id_for_user(
            invoice_id=invoice_id,
            user=request.user,
        )

        serializer = InvoiceDetailSerializer(
            invoice,
        )

        return Response(
            serializer.data,
        )

class ClientInvoicePDFAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
    ]

    def get(self, request, invoice_id):
        invoice = get_invoice_by_id_for_user(
            invoice_id=invoice_id,
            user=request.user,
        )

        return build_invoice_pdf_response(
            invoice=invoice,
        )


class ManagerPaymentListAPIView(ListAPIView):
    """
    Список всех платежей для менеджеров и администраторов.
    """
    serializer_class = ManagerPaymentListSerializer

    permission_classes = (
        IsManagerOrAdmin,
    )

    def get_queryset(self):
        return get_payments_for_manager()


class ManagerPaymentDetailAPIView(RetrieveAPIView):
    """
        Детальная информация о платеже
        для менеджера и администратора.
        """
    serializer_class = ManagerPaymentDetailSerializer

    permission_classes = (
        IsManagerOrAdmin,
    )

    def get_queryset(self):
        return get_payments_for_manager()


class ManagerPaymentHistoryAPIView(
    ListAPIView,
):

    permission_classes = (
        IsManagerOrAdmin,
    )

    serializer_class = PaymentHistorySerializer

    def get_queryset(self):
        payment = get_object_or_404(
            Payment,
            pk=self.kwargs["pk"],
        )

        return get_payment_history(
            payment=payment,
        )

class ManagerInvoiceCreateAPIView(APIView):
    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, order_id):
        order = get_object_or_404(
            Order,
            pk=order_id,
        )

        try:
            invoice = create_invoice_for_order(
                order=order,
            )

        except DjangoValidationError as exc:
            raise DRFValidationError(
                {
                    "detail": exc.messages[0],
                },
            ) from exc

        return Response(
            {
                "id": invoice.pk,
                "invoice_number": invoice.invoice_number,
            },
            status=status.HTTP_201_CREATED,
        )

class ManagerInvoiceDetailAPIView(APIView):

    permission_classes = (
        IsManagerOrAdmin,
    )

    def get(
        self,
        request,
        invoice_id,
    ):
        invoice = get_object_or_404(
            Invoice,
            pk=invoice_id,
        )

        serializer = ManagerInvoiceDetailSerializer(
            invoice,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class ManagerInvoicePdfAPIView(APIView):

    permission_classes = (
        IsManagerOrAdmin,
    )

    def get(
        self,
        request,
        invoice_id,
    ):

        invoice = get_object_or_404(
            Invoice,
            pk=invoice_id,
        )

        return build_invoice_pdf_response(
            invoice=invoice,
        )


class ManagerInvoiceCancelAPIView(APIView):

    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, invoice_id):

        invoice = get_object_or_404(
            Invoice,
            pk=invoice_id,
        )

        try:
            cancel_invoice(
                invoice=invoice,
                cancelled_by=request.user,
                comment=request.data.get(
                    "comment",
                    "",
                ),
            )


        except DjangoValidationError as exc:

            raise DRFValidationError(

                {

                    "detail": exc.messages[0],

                }

            ) from exc

        return Response(
            status=status.HTTP_200_OK,
        )


class ManagerRecordReceiptAPIView(APIView):
    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, order_id):
        order = get_object_or_404(
            Order,
            pk=order_id,
        )

        serializer = ManualPaymentReceiptSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            payment = record_manual_order_payment(
                order=order,
                amount=serializer.validated_data["amount"],
                method=serializer.validated_data["method"],
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except DjangoValidationError as exc:
            raise DRFValidationError(
                {
                    "detail": exc.messages[0],
                },
            ) from exc

        return Response(
            ManagerPaymentDetailSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class ManagerRecordAccountReceiptAPIView(APIView):
    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, account_id):
        account = get_object_or_404(
            CustomerAccount,
            pk=account_id,
        )

        serializer = ManualPaymentReceiptSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            payment = record_manual_account_payment(
                account=account,
                amount=serializer.validated_data["amount"],
                method=serializer.validated_data["method"],
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except DjangoValidationError as exc:
            raise DRFValidationError(
                {
                    "detail": exc.messages[0],
                },
            ) from exc

        return Response(
            ManagerPaymentDetailSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class ManagerCancelReceiptAPIView(APIView):
    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, payment_id):
        queryset = (
            Payment.objects.filter(
                provider=PaymentProvider.MANUAL,
                status__in=(
                    PaymentStatus.PAID,
                    PaymentStatus.CANCELLED,
                ),
                deposit_transaction__isnull=False,
            )
            .select_related(
                "order",
                "deposit_transaction__account__user",
            )
        )
        payment = get_object_or_404(
            queryset,
            pk=payment_id,
        )

        serializer = ManualReceiptCancellationSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            payment = cancel_manual_order_payment(
                payment=payment,
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except DjangoValidationError as exc:
            raise DRFValidationError(
                {
                    "detail": exc.messages[0],
                },
            ) from exc

        return Response(
            ManagerPaymentDetailSerializer(payment).data,
            status=status.HTTP_200_OK,
        )


class ManagerRecordAccountPayoutAPIView(APIView):
    permission_classes = (
        IsManagerOrAdmin,
    )

    def post(self, request, account_id):
        account = get_object_or_404(
            CustomerAccount,
            pk=account_id,
        )

        serializer = ManualAccountPayoutSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            payout = record_manual_account_payout(
                account=account,
                amount=serializer.validated_data["amount"],
                method=serializer.validated_data["method"],
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except DjangoValidationError as exc:
            raise DRFValidationError(
                {
                    "detail": exc.messages[0],
                },
            ) from exc

        return Response(
            ManagerCustomerPayoutSerializer(payout).data,
            status=status.HTTP_201_CREATED,
        )