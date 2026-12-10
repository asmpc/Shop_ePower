import re
from urllib.parse import urlsplit

from django.conf import settings
from django.core import mail
from django.test import Client, TestCase, override_settings
from django.urls import resolve, reverse

from shop_epower.accounts.tests.helpers import create_test_user


class TestsFrontendAuth(TestCase):

    # Подготавливаем тестового пользователя,
    # который будет использоваться для login/logout/profile/password reset тестов.
    def setUp(self):

        self.user = create_test_user(
            email='test@test.com',
            username='testuser',
            password='strongpassword123'
        )

    # Проверяем, что страница логина открывается
    # и возвращает HTTP 200.
    def test_login_page_open(self):

        response = self.client.get(
            reverse('accounts:login'),

        )

        self.assertEqual(
            response.status_code,
            200
        )

    # Проверяем, что страница регистрации открывается
    # и возвращает HTTP 200.
    def test_register_page_open(self):

        response = self.client.get(
            reverse('accounts:register'),
        )

        self.assertEqual(
            response.status_code,
            200
        )

    # Проверяем, что пользователь может авторизоваться
    # через frontend login form.
    def test_user_can_login(self):

        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'test@test.com',
                'password': 'strongpassword123',
            },
            follow=True
        )

        self.assertTrue(
            response.context['user'].is_authenticated
        )

    # Проверяем, что авторизованный пользователь может выйти из аккаунта
    # через frontend logout view.
    def test_user_can_logout(self):

        self.client.login(
            username='test@test.com',
            password='strongpassword123'
        )

        response = self.client.post(
            reverse('accounts:logout'),
            follow=True
        )

        self.assertFalse(
            response.context['user'].is_authenticated
        )

    # Проверяем, что страница профиля защищена авторизацией:
    # неавторизованный пользователь получает redirect на login.
    def test_profile_requires_auth(self):

        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(
            response.status_code,
            302
        )

        self.assertIn(
            reverse('accounts:login'),
            response.url
        )

    # Проверяем, что авторизованный пользователь может открыть страницу профиля.
    def test_authenticated_user_can_open_profile(self):

        self.client.login(
            username='test@test.com',
            password='strongpassword123'
        )

        response = self.client.get(
            reverse('accounts:profile')
        )

        self.assertEqual(
            response.status_code,
            200
        )

    # Проверяем письмо восстановления на RU/ENG
    # и доступность формы смены пароля.
    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    )
    def test_user_can_reset_password(self):
        cases = (
            (
                "ru",
                "Сброс пароля",
                "Чтобы сбросить пароль, перейдите по ссылке:",
                "Новый пароль",
                "Ссылка для сброса пароля недействительна или устарела.",
            ),
            (
                "en",
                "Password reset",
                "To reset your password, follow this link:",
                "Set new password",
                "The password reset link is invalid or has expired.",
            ),
        )

        for language, subject, body_text, title, invalid_text in cases:
            with self.subTest(language=language):
                client = Client()
                client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
                mail.outbox.clear()

                response = client.post(
                    reverse("accounts:password_reset"),
                    data={"email": self.user.email},
                )

                self.assertRedirects(
                    response,
                    reverse("accounts:password_reset_done"),
                    fetch_redirect_response=False,
                )
                self.assertEqual(len(mail.outbox), 1)

                message = mail.outbox[0]
                self.assertEqual(message.to, [self.user.email])
                self.assertIn(subject, message.subject)
                self.assertIn(body_text, message.body)

                # Находим настоящую ссылку в полученном письме.
                link = re.search(r"https?://[^\s<>]+", message.body)
                self.assertIsNotNone(link)

                reset_path = urlsplit(link.group()).path
                self.assertEqual(
                    resolve(reset_path).view_name,
                    "accounts:password_reset_confirm",
                )

                # Открываем форму и проверяем её язык.
                response = client.get(reset_path, follow=True)
                self.assertTrue(response.context["validlink"])
                self.assertContains(
                    response,
                    f"<title>{title}</title>",
                    html=True,
                )
                self.assertContains(response, 'name="new_password1"')
                self.assertContains(response, 'name="new_password2"')

                # Отправляем новый пароль по адресу открытой формы.
                new_password = f"NewStrongPassword-{language}-2026!"
                response = client.post(
                    response.wsgi_request.path,
                    data={
                        "new_password1": new_password,
                        "new_password2": new_password,
                    },
                )
                self.assertRedirects(
                    response,
                    reverse("accounts:password_reset_complete"),
                )

                self.user.refresh_from_db()
                self.assertTrue(
                    self.user.check_password(new_password),
                )

                # После смены пароля прежняя ссылка недействительна.
                response = client.get(reset_path)
                self.assertFalse(response.context["validlink"])
                self.assertContains(response, invalid_text)
                self.assertNotContains(
                    response,
                    'name="new_password1"',
                )