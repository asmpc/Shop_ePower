from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

from shop_epower.payments.models import Invoice
from shop_epower.payments.services import build_invoice_pdf_response


@login_required
def client_invoice_pdf_view(
    request,
    pk,
):
    invoice = get_object_or_404(
        Invoice.objects
        .select_related(
            "order",
            "payment",
        )
        .prefetch_related(
            "order__items",
        ),
        pk=pk,
        order__user=request.user,
    )

    return build_invoice_pdf_response(
        invoice=invoice,
    )