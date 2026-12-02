from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from shop_epower.orders.models import DeliveryMethod
from shop_epower.payments.models import PaymentMethod
from shop_epower.payments.services import validate_payment_method_for_delivery


class TestsPaymentValidators(SimpleTestCase):
    # При самовывозе разрешена оплата при получении.
    def test_on_receipt_payment_is_allowed_for_pickup(self):
        validate_payment_method_for_delivery(
            delivery_method=DeliveryMethod.PICKUP,
            payment_method=PaymentMethod.ON_RECEIPT,
        )

    # При доставке оплата при получении запрещена.
    def test_on_receipt_payment_is_not_allowed_for_shipping(self):
        with self.assertRaises(ValidationError):
            validate_payment_method_for_delivery(
                delivery_method=DeliveryMethod.SHIPPING,
                payment_method=PaymentMethod.ON_RECEIPT,
            )

    # Оплата по счёту совместима с доставкой.
    def test_invoice_payment_is_allowed_for_shipping(self):
        validate_payment_method_for_delivery(
            delivery_method=DeliveryMethod.SHIPPING,
            payment_method=PaymentMethod.INVOICE,
        )

    # ONLINE совместим с доставкой по правилу способов оплаты.
    # Доступность самой интеграции проверяется отдельно при оформлении.
    def test_online_payment_is_allowed_for_shipping(self):
        validate_payment_method_for_delivery(
            delivery_method=DeliveryMethod.SHIPPING,
            payment_method=PaymentMethod.ONLINE,
        )