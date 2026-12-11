from decimal import Decimal

from shop_epower.core.currency import get_base_currency
from shop_epower.orders.models import (
    Order,
    OrderItem,
    OrderItemChange,
    OrderItemChangeType,
    OrderStatus,
)


def create_test_order(
    *,
    user,
    total_price=Decimal("100.00"),
    status=OrderStatus.NEW,
    **kwargs,
):
    defaults = {
        "is_legal_entity": False,
        "customer_name": user.get_full_name() or user.username,
        "customer_email": user.email,
        "customer_phone": getattr(user, "phone", ""),
        "company_name": "",
        "tax_id": "",
        "legal_address": "",
        "bank_name": "",
        "bank_account": "",
        "currency_snapshot": get_base_currency(),
        "delivery_method": "pickup",
        "delivery_provider": "",
        "delivery_address": "",
        "delivery_comment": "",
    }
    defaults.update(kwargs)

    return Order.objects.create(
        user=user,
        status=status,
        total_price=total_price,
        **defaults,
    )

def create_test_order_item(
    *,
    order,
    product,
    unit_price=Decimal("100.00"),
    quantity=1,
    **kwargs,
):
    unit_price = Decimal(unit_price)
    defaults = {
        "product_name": product.name,
        "total_price": unit_price * quantity,
        "currency_snapshot": order.currency_snapshot,
    }
    defaults.update(kwargs)

    return OrderItem.objects.create(
        order=order,
        product=product,
        unit_price=unit_price,
        quantity=quantity,
        **defaults,
    )


def create_test_order_item_change(
    *,
    order,
    changed_by,
    old_quantity=2,
    new_quantity=1,
    unit_price=Decimal("100.00"),
    **kwargs,
):
    unit_price = Decimal(unit_price)

    defaults = {
        "order_item_id_snapshot": 101,
        "change_type": OrderItemChangeType.REDUCED,
        "product_name": "Original product",
        "unit_price": unit_price,
        "old_quantity": old_quantity,
        "new_quantity": new_quantity,
        "old_order_total": unit_price * old_quantity,
        "new_order_total": unit_price * new_quantity,
        "currency_snapshot": order.currency_snapshot,
        "reason": "Customer requested fewer units.",
    }
    defaults.update(kwargs)

    return OrderItemChange.objects.create(
        order=order,
        changed_by=changed_by,
        **defaults,
    )
