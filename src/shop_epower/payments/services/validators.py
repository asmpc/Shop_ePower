from django.core.exceptions import ValidationError
from django.utils.translation import gettext

from shop_epower.orders.models import DeliveryMethod
from shop_epower.payments.models import PaymentMethod


def validate_payment_method_for_delivery(
    *,
    delivery_method,
    payment_method,
):
    """
    Проверяет допустимость способа оплаты
    для выбранного способа доставки.
    """

    if (
        delivery_method == DeliveryMethod.SHIPPING
        and payment_method == PaymentMethod.ON_RECEIPT
    ):
        raise ValidationError(
            gettext("Payment on receipt is allowed only for pickup.")
        )