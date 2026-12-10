from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse


class TestsLanguageSwitching(SimpleTestCase):
    def test_russian_is_default_regardless_of_browser_language(self):
        """
        Новый посетитель получает русский язык независимо
        от языковых предпочтений браузера.
        """
        browser_headers = (
            {},
            {"HTTP_ACCEPT_LANGUAGE": "en"},
            {"HTTP_ACCEPT_LANGUAGE": "ru"},
        )

        for headers in browser_headers:
            with self.subTest(headers=headers):
                response = self.client.get("/", **headers)

                self.assertEqual(
                    response.headers.get("Content-Language"),
                    "ru",
                )

    def test_language_choice_is_saved_and_preserves_return_url(self):
        """
        Выбранный язык сохраняется, а переключение
        сохраняет страницу и параметры поиска.
        """
        return_url = "/shop/?q=Atlas&page=2"

        for language, browser_language in (
            ("en", "ru"),
            ("ru", "en"),
        ):
            with self.subTest(language=language):
                response = self.client.post(
                    reverse("set_language"),
                    data={
                        "language": language,
                        "next": return_url,
                    },
                )

                self.assertRedirects(
                    response,
                    return_url,
                    fetch_redirect_response=False,
                )

                language_cookie = response.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ]
                self.assertEqual(language_cookie.value, language)
                self.assertGreater(
                    int(language_cookie["max-age"]),
                    0,
                )

                next_response = self.client.get(
                    return_url,
                    HTTP_ACCEPT_LANGUAGE=browser_language,
                )
                self.assertEqual(
                    next_response.headers.get("Content-Language"),
                    language,
                )

                self.assertContains(
                    next_response,
                    f'<html lang="{language}">',
                )
                self.assertContains(
                    next_response,
                    f'action="{reverse("set_language")}"',
                )
                self.assertContains(
                    next_response,
                    '<input type="hidden" name="next" '
                    f'value="{return_url}">',
                    html=True,
                )
                self.assertContains(
                    next_response,
                    'name="language"',
                    count=2,
                )
                self.assertContains(next_response, 'value="ru"')
                self.assertContains(next_response, 'value="en"')
