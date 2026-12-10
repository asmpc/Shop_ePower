from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext, pgettext_lazy
from django.utils.translation import gettext_lazy as _


class ChatRoomStatus(models.TextChoices):
    OPEN = "open", pgettext_lazy("chat status", "Open")
    IN_PROGRESS = "in_progress", _("In progress")
    CLOSED = "closed", _("Closed")


class ChatRoom(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_rooms",
        verbose_name=_("User"),
    )

    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="managed_chat_rooms",
        null=True,
        blank=True,
        verbose_name=_("Manager"),
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.SET_NULL,
        related_name="chat_rooms",
        null=True,
        blank=True,
        verbose_name=_("Order"),
    )

    status = models.CharField(
        max_length=20,
        choices=ChatRoomStatus.choices,
        default=ChatRoomStatus.OPEN,
        verbose_name=_("Status"),
    )

    closed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Closed at"),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created at"),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated at"),
    )

    class Meta:
        ordering = ["-updated_at", "-created_at"]
        verbose_name = _("Chat room")
        verbose_name_plural = _("Chat rooms")

    def __str__(self):
        return gettext("Chat room #%(room_id)s — %(status)s") % {
            "room_id": self.pk,
            "status": self.get_status_display(),
        }

    def close(self):
        self.status = ChatRoomStatus.CLOSED
        self.closed_at = timezone.now()
