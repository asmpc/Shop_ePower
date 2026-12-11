from io import BytesIO

from django.http import HttpResponse
from django.utils.formats import date_format, number_format
from django.utils.timezone import localtime
from django.utils.translation import gettext, pgettext
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from shop_epower.payments.models import InvoiceStatus
from shop_epower.pdf import (
    build_party_lines,
    draw_pdf_footer,
    get_pdf_styles,
    safe_text,
)


def _build_header(
    *,
    invoice,
    styles,
):
    """
    Builds the invoice header.
    """

    header_left = [
        Paragraph(
            safe_text(
                invoice.seller_short_company_name
                or invoice.seller_company_name,
            ),
            styles["CompanyTitle"],
        ),
        Paragraph(
            gettext("Business document"),
            styles["Normal"],
        ),
    ]

    header_right = [
        Paragraph(
            gettext("INVOICE"),
            styles["InvoiceTitle"],
        ),
        Paragraph(
            (
                f"<b>{gettext('Number:')}</b> "
                f"{safe_text(invoice.invoice_number)}"
            ),
            styles["InvoiceMeta"],
        ),
        Paragraph(
            (
                f"<b>{gettext('Date:')}</b> "
                f"{date_format(localtime(invoice.created_at), 'SHORT_DATE_FORMAT')}"
            ),
            styles["InvoiceMeta"],
        ),
        Paragraph(
            (
                f"<b>{gettext('Status:')}</b> "
                f"{safe_text(invoice.get_status_display())}"
            ),
            styles["InvoiceMeta"],
        ),
    ]

    header_table = Table(
        [
            [
                header_left,
                header_right,
            ]
        ],
        colWidths=[
            90 * mm,
            90 * mm,
        ],
    )

    header_table.setStyle(
        TableStyle(
            [
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
            ]
        )
    )

    return [
        header_table,
        Spacer(
            1,
            8,
        ),
    ]

def _build_parties(
    *,
    invoice,
    styles,
):
    """
    Builds seller and buyer sections.
    """

    seller_values = [
        (
            gettext("Company"),
            invoice.seller_company_name,
        ),
        (
            gettext("Tax ID"),
            invoice.seller_tax_id,
        ),
        (
            gettext("Legal address"),
            invoice.seller_legal_address,
        ),
        (
            gettext("Actual address"),
            invoice.seller_actual_address,
        ),
        (
            gettext("Bank"),
            invoice.seller_bank_name,
        ),
        (
            gettext("Bank account"),
            invoice.seller_bank_account,
        ),
        (
            gettext("Bank code"),
            invoice.seller_bank_code,
        ),
        (
            gettext("Correspondent account"),
            invoice.seller_correspondent_account,
        ),
        (
            gettext("Phone"),
            invoice.seller_phone,
        ),
        (
            gettext("Email"),
            invoice.seller_email,
        ),
    ]

    buyer_values = [
        (
            pgettext("buyer", "Name"),
            invoice.buyer_name,
        ),
        (
            gettext("Email"),
            invoice.buyer_email,
        ),
        (
            gettext("Phone"),
            invoice.buyer_phone,
        ),
        (
            gettext("Address"),
            invoice.buyer_address,
        ),
    ]

    if invoice.buyer_is_legal_entity:
        buyer_values.extend(
            [
                (
                    gettext("Company"),
                    invoice.buyer_company_name,
                ),
                (
                    gettext("Tax ID"),
                    invoice.buyer_tax_id,
                ),
                (
                    gettext("Legal address"),
                    invoice.buyer_legal_address,
                ),
                (
                    gettext("Bank"),
                    invoice.buyer_bank_name,
                ),
                (
                    gettext("Bank account"),
                    invoice.buyer_bank_account,
                ),
            ]
        )

    parties_table = Table(
        [
            [
                build_party_lines(
                    title=gettext("Seller"),
                    values=seller_values,
                    styles=styles,
                ),
                build_party_lines(
                    title=gettext("Buyer"),
                    values=buyer_values,
                    styles=styles,
                ),
            ]
        ],
        colWidths=[
            88 * mm,
            88 * mm,
        ],
        hAlign="LEFT",
    )

    parties_table.setStyle(
        TableStyle(
            [
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),
                (
                    "INNERGRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.lightgrey,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.whitesmoke,
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    return [
        parties_table,
        Spacer(
            1,
            16,
        ),
        Paragraph(
            gettext("Order items"),
            styles["SectionTitle"],
        ),
    ]

def _build_items_table(
    *,
    invoice,
    styles,
):
    """
    Builds the invoice order items table.
    """

    table_data = [
        [
            Paragraph(
                "#",
                styles["TableHeader"],
            ),
            Paragraph(
                gettext("Product"),
                styles["TableHeader"],
            ),
            Paragraph(
                gettext("Quantity"),
                styles["TableHeader"],
            ),
            Paragraph(
                gettext("Unit price"),
                styles["TableHeader"],
            ),
            Paragraph(
                gettext("Total"),
                styles["TableHeader"],
            ),
        ]
    ]

    for index, item in enumerate(
        invoice.items.all(),
        start=1,
    ):
        table_data.append(
            [
                Paragraph(
                    str(index),
                    styles["TableText"],
                ),
                Paragraph(
                    safe_text(
                        item.product_name,
                    ),
                    styles["TableText"],
                ),
                Paragraph(
                    str(item.quantity),
                    styles["TableNumber"],
                ),
                Paragraph(
                    (
                        f"{number_format(item.unit_price, decimal_pos=2)} "
                        f"{safe_text(item.currency_snapshot)}"
                    ),
                    styles["TableNumber"],
                ),
                Paragraph(
                    (
                        f"{number_format(item.total_price, decimal_pos=2)} "
                        f"{safe_text(item.currency_snapshot)}"
                    ),
                    styles["TableNumber"],
                ),
            ]
        )

    items_table = Table(
        table_data,
        colWidths=[
            10 * mm,
            70 * mm,
            30 * mm,
            35 * mm,
            35 * mm,
        ],
        repeatRows=1,
        hAlign="LEFT",
    )

    items_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#E9ECEF"),
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.75,
                    colors.grey,
                ),
                (
                    "INNERGRID",
                    (0, 0),
                    (-1, -1),
                    0.25,
                    colors.lightgrey,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "ALIGN",
                    (0, 1),
                    (0, -1),
                    "CENTER",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    return [
        items_table,
        Spacer(
            1,
            14,
        ),
    ]

def _build_total_section(
    *,
    invoice,
    styles,
):
    """
    Builds the invoice total section.
    """

    total_table = Table(
        [
            [
                Paragraph(
                    gettext("TOTAL"),
                    styles["Total"],
                ),
                Paragraph(
                    (
                        f"{number_format(invoice.amount, decimal_pos=2)} "
                        f"{safe_text(invoice.currency_snapshot)}"
                    ),
                    styles["Total"],
                ),
            ]
        ],
        colWidths=[
            125 * mm,
            55 * mm,
        ],
    )

    total_table.setStyle(
        TableStyle(
            [
                (
                    "LINEABOVE",
                    (0, 0),
                    (-1, 0),
                    1,
                    colors.black,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    0,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    return [
        KeepTogether(
            [
                total_table,
                Spacer(
                    1,
                    16,
                ),
            ]
        )
    ]

def _build_cancellation_section(
    *,
    invoice,
    styles,
):
    """
    Builds the invoice cancellation section.
    """

    cancellation_details = [
        Paragraph(
            gettext("Cancellation information"),
            styles["SectionTitle"],
        ),
        Paragraph(
            (
                f"<b>{gettext('Comment:')}</b> "
                f"{safe_text(invoice.cancel_comment)}"
            ),
            styles["Normal"],
        ),
    ]

    if invoice.cancelled_at:
        cancellation_details.append(
            Paragraph(
                (
                    f"<b>{gettext('Cancelled at:')}</b> "
                    f"{date_format(localtime(invoice.cancelled_at), 'SHORT_DATETIME_FORMAT')}"
                ),
                styles["Normal"],
            )
        )

    if invoice.cancelled_by:
        cancellation_details.append(
            Paragraph(
                (
                    f"<b>{gettext('Cancelled by:')}</b> "
                    f"{safe_text(invoice.cancelled_by)}"
                ),
                styles["Normal"],
            )
        )

    cancellation_table = Table(
        [
            [
                cancellation_details,
            ]
        ],
        colWidths=[
            180 * mm,
        ],
    )

    cancellation_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.mistyrose,
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.75,
                    colors.darkred,
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    return [
        Spacer(
            1,
            4,
        ),
        cancellation_table,
    ]

def _build_cancelled_banner(
    *,
    styles,
):
    """
    Builds the cancelled invoice banner.
    """

    cancelled_banner = Table(
        [
            [
                Paragraph(
                    gettext("INVOICE CANCELLED"),
                    styles["CancelledTitle"],
                )
            ]
        ],
        colWidths=[
            180 * mm,
        ],
    )

    cancelled_banner.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.mistyrose,
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    1,
                    colors.darkred,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    return [
        cancelled_banner,
        Spacer(
            1,
            12,
        ),
    ]


def generate_invoice_pdf(
    *,
    invoice,
) -> bytes:
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        title=invoice.invoice_number,
        author="Shop ePower",
        subject=gettext("Invoice"),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=20 * mm,
    )

    styles = get_pdf_styles()

    elements = []

    elements.extend(
        _build_header(
            invoice=invoice,
            styles=styles,
        )
    )

    if invoice.status == InvoiceStatus.CANCELLED:
        elements.extend(
            _build_cancelled_banner(
                styles=styles,
            )
        )

    elements.extend(
        _build_parties(
            invoice=invoice,
            styles=styles,
        )
    )

    elements.extend(
        _build_items_table(
            invoice=invoice,
            styles=styles,
        )
    )

    elements.extend(
        _build_total_section(
            invoice=invoice,
            styles=styles,
        )
    )

    if invoice.status == InvoiceStatus.CANCELLED:
        elements.extend(
            _build_cancellation_section(
                invoice=invoice,
                styles=styles,
            )
        )

    elements.extend(
        [
            Spacer(
                1,
                18,
            ),
            Paragraph(
                gettext("Thank you for your business."),
                styles["ThankYou"],
            ),
        ]
    )

    document.build(
        elements,
        onFirstPage=draw_pdf_footer,
        onLaterPages=draw_pdf_footer,
    )

    pdf = buffer.getvalue()
    buffer.close()

    return pdf

def build_invoice_pdf_response(
    *,
    invoice,
):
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
