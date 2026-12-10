from django import forms
from django.utils.translation import gettext_lazy as _

from shop_epower.orders.models import Order


class ChatRoomCreateForm(forms.Form):
    order = forms.ModelChoiceField(
        label=_("Order"),
        queryset=Order.objects.none(),
        required=False,
        empty_label=_("General question"),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields["order"].queryset = Order.objects.filter(
                user=user,
            )

class ChatMessageForm(forms.Form):
    text = forms.CharField(
        label=_("Text"),
        widget=forms.Textarea(
            attrs={
                "rows": 4,
            }
        )
    )

    files = forms.FileField(
        label=_("Files"),
        required=False,
    )
