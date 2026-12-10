from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse


class TestsPublicPageTranslations(SimpleTestCase):
    def test_public_pages_follow_selected_language(self):
        """
        Заголовки и основные надписи общедоступных страниц
        соответствуют выбранному языку.
        """
        pages = (
            (
                "home",
                ("Home", "Главная"),
                (
                    "Electrical equipment online store",
                    "Интернет-магазин электротехнической продукции",
                ),
            ),
            (
                "accounts:login",
                ("Login", "Войти"),
                ("Forgot your password?", "Забыли пароль?"),
            ),
            (
                "accounts:register",
                ("Registration", "Регистрация"),
                ("Sign up", "Зарегистрироваться"),
            ),
            (
                "accounts:password_reset",
                ("Password reset", "Сброс пароля"),
                ("Send reset link", "Отправить ссылку"),
            ),
            (
                "accounts:password_reset_done",
                ("Email sent", "Письмо отправлено"),
                (
                    "Check your email for the password reset link.",
                    "Проверьте почту: мы отправили ссылку для сброса пароля.",
                ),
            ),
            (
                "accounts:password_reset_complete",
                ("Password changed", "Пароль изменён"),
                (
                    "Your password has been successfully updated.",
                    "Ваш пароль успешно изменён.",
                ),
            ),
        )

        for language, index in (("ru", 1), ("en", 0)):
            self.client.cookies[
                settings.LANGUAGE_COOKIE_NAME
            ] = language

            for url_name, titles, texts in pages:
                with self.subTest(
                    language=language,
                    page=url_name,
                ):
                    response = self.client.get(reverse(url_name))

                    self.assertContains(
                        response,
                        f"<title>{titles[index]}</title>",
                        html=True,
                    )
                    self.assertContains(response, texts[index])