from django.conf import settings
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _


class ChatMessage(models.Model):
    room = models.ForeignKey(
        "chat.ChatRoom",
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name=_("Room"),
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_messages",
        verbose_name=_("Sender"),
    )

    text = models.TextField(verbose_name=_("Text"))

    is_read = models.BooleanField(
        default=False,
        verbose_name=_("Is read"),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created at"),
    )

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("Chat message")
        verbose_name_plural = _("Chat messages")

    def __str__(self):
        return gettext("Message #%(message_id)s in room #%(room_id)s") % {
            "message_id": self.pk,
            "room_id": self.room_id,
        }
