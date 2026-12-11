from django.db import models
from django.utils.translation import gettext_lazy as _


class ChatAttachment(models.Model):
    message = models.ForeignKey(
        "chat.ChatMessage",
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name=_("Message"),
    )

    file = models.FileField(
        upload_to="chat/attachments/",
        verbose_name=_("File"),
    )

    original_name = models.CharField(
        max_length=255,
        verbose_name=_("Original name"),
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Uploaded at"),
    )

    class Meta:
        ordering = ["uploaded_at"]
        verbose_name = _("Chat attachment")
        verbose_name_plural = _("Chat attachments")

    def __str__(self):
        return self.original_name
