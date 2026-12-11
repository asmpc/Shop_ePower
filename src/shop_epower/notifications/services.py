from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils.formats import number_format
from django.utils.translation import gettext, override

from shop_epower.orders.models import Order

User = get_user_model()


def send_order_created_email_to_customer(order: Order, *, language=None):
    """Send the customer email in the language captured at checkout."""
    language = language if language in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE
    with override(language):
        subject = gettext("Your Order #%(order_id)s has been created") % {
            "order_id": order.id,
        }
        message = gettext(
            "Hello %(name)s,\n\n"
            "Your order #%(order_id)s has been successfully created.\n"
            "Total: %(amount)s %(currency)s.\nThank you for shopping with us!"
        ) % {
            "name": order.customer_name,
            "order_id": order.id,
            "amount": number_format(order.total_price, decimal_pos=2),
            "currency": order.currency_snapshot,
        }
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.customer_email],
            fail_silently=False,
        )


def send_order_created_notification_to_managers(order: Order):
    """Staff notifications always use Russian, independently of checkout."""
    managers = User.objects.filter(is_staff=True)
    recipient_list = [manager.email for manager in managers if manager.email]
    if not recipient_list:
        return

    with override("ru"):
        subject = gettext("New Order #%(order_id)s Created") % {"order_id": order.id}
        message = gettext(
            "Order #%(order_id)s has been created by %(name)s (%(email)s). "
            "Total: %(amount)s %(currency)s."
        ) % {
            "order_id": order.id,
            "name": order.customer_name,
            "email": order.customer_email,
            "amount": number_format(order.total_price, decimal_pos=2),
            "currency": order.currency_snapshot,
        }
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )
