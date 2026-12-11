from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escapejs
from django.utils.translation import override
from rest_framework.test import APIClient

from shop_epower.accounts.tests.helpers import create_test_user
from shop_epower.chat.forms import ChatMessageForm, ChatRoomCreateForm
from shop_epower.chat.models import ChatRoomStatus
from shop_epower.chat.services import send_chat_message
from shop_epower.chat.tests.helpers import (
    create_test_chat_message,
    create_test_chat_room,
)


class TestsChatLocalization(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = create_test_user()
        cls.room = create_test_chat_room(user=cls.user)
        cls.message = create_test_chat_message(room=cls.room, sender=cls.user, text="Original message / Исходное сообщение")

    def setUp(self):
        self.client.force_login(self.user)

    def test_chat_pages_and_form_labels_switch_language_without_translating_messages(self):
        cases = (
            (None, "Чаты", f"Чат #{self.room.pk}", "Общий вопрос", "Текст", "Вы уверены, что хотите закрыть этот чат?"),
            ("en", "Chat rooms", f"Chat room #{self.room.pk}", "General question", "Text", "Are you sure you want to close this chat?"),
        )
        for language, list_title, title, general_question, text_label, confirmation in cases:
            with self.subTest(language=language):
                if language is None:
                    self.client.cookies.pop(settings.LANGUAGE_COOKIE_NAME, None)
                else:
                    self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = self.client.get(reverse("chat:room_list"))
                self.assertContains(response, list_title)
                self.assertEqual([room.pk for room in response.context["rooms"]], [self.room.pk])
                response = self.client.get(reverse("chat:room_detail", args=[self.room.pk]))
                self.assertContains(response, title)
                self.assertContains(response, self.message.text)
                self.assertContains(response, f"confirm('{escapejs(confirmation)}')")
                self.assertEqual(response.context["form"].fields["text"].label, text_label)
                self.assertEqual(response.context["room"].status, "open")
                with override(language or "ru"):
                    self.assertEqual(ChatRoomCreateForm(user=self.user).fields["order"].empty_label, general_question)
                    self.assertEqual(ChatMessageForm().fields["text"].label, text_label)

    def test_closed_room_errors_are_localized_in_service_and_api(self):
        self.room.status = ChatRoomStatus.CLOSED
        self.room.save(update_fields=["status"])
        client = APIClient()
        client.force_authenticate(self.user)
        for language, error in (
            ("ru", "Нельзя отправить сообщение в закрытый чат"),
            ("en", "Cannot send message to closed room"),
        ):
            with self.subTest(language=language), override(language):
                with self.assertRaisesMessage(PermissionDenied, error):
                    send_chat_message(room=self.room, sender=self.user, text="Unsent message")
                client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                response = client.post(reverse("chat_api:chat-room-send", args=[self.room.pk]), {"text": "Unsent message"})
                self.assertEqual(response.status_code, 403)
                self.assertEqual(str(response.data["detail"]), error)
                self.assertEqual(self.room.messages.count(), 1)
