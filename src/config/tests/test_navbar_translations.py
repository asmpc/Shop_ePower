from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.middleware.csrf import get_token
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase
from django.utils.translation import override

from shop_epower.core.tests.helpers import normalized_html_text


class TestsNavbarTranslations(SimpleTestCase):
    def setUp(self):
        User = get_user_model()

        self.request = RequestFactory().get("/shop/")
        self.csrf_token = get_token(self.request)
        self.users = {
            "guest": AnonymousUser(),
            "client": User(username="client", role="client"),
            "manager": User(username="manager", role="manager"),
            "admin": User(username="admin", role="admin"),
        }

    def test_navbar_is_translated_for_all_roles(self):
        """
        Навбар показывает переведённые пункты
        для гостя, клиента, менеджера и администратора.
        """
        common_labels = (
            ("Catalog", "Каталог"),
            ("My orders", "Мои заказы"),
        )
        staff_labels = (
            ("Manage orders", "Управление заказами"),
            ("Unpaid shipments", "Неоплаченные отгрузки"),
            ("Finances", "Финансы"),
            ("Payments", "Денежные операции"),
            ("Customer accounts", "Финансовые счета"),
            ("Transaction journal", "Журнал транзакций"),
            ("Chat rooms", "Чаты"),
            ("Logout", "Выйти"),
        )
        role_labels = {
            "guest": (
                ("Login", "Войти"),
                ("Registration", "Регистрация"),
            ),
            "client": (
                ("My chats", "Мои чаты"),
                ("Create chat", "Создать чат"),
                ("Logout", "Выйти"),
            ),
            "manager": staff_labels,
            "admin": staff_labels,
        }

        for language in ("ru", "en"):
            for role, user in self.users.items():
                with self.subTest(language=language, role=role):
                    self.request.user = user

                    with override(language):
                        rendered = render_to_string(
                            "includes/navbar.html",
                            {
                                "request": self.request,
                                "user": user,
                                "csrf_token": self.csrf_token,
                            },
                        )

                    text = normalized_html_text(rendered)

                    for english, russian in (
                        common_labels + role_labels[role]
                    ):
                        if language == "ru":
                            expected, other = russian, english
                        else:
                            expected, other = english, russian

                        self.assertIn(expected, text)
                        self.assertNotIn(other, text)
