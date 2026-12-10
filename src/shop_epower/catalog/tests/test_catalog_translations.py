from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils.html import strip_tags

from shop_epower.catalog.tests.helpers import create_test_product
from shop_epower.suppliers.tests.helpers import (
    create_test_supplier,
    create_test_supplier_product,
)


class TestsCatalogTranslations(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = create_test_product(name="Atlas Switch")

        own_supplier = create_test_supplier()
        external_supplier = create_test_supplier(
            name="External Supplier",
            is_own=False,
        )

        create_test_supplier_product(
            supplier=own_supplier,
            product=cls.product,
            stock_quantity=3,
        )
        create_test_supplier_product(
            supplier=external_supplier,
            product=cls.product,
            stock_quantity=7,
            lead_time_days=5,
        )

    def test_product_list_is_translated(self):
        # В каждой паре сначала английский, затем русский перевод.
        labels = (
            ("Apply", "Применить"),
            ("Reset filters", "Сбросить фильтры"),
            ("Add to cart", "В корзину"),
            ("View", "Подробнее"),
            ("In stock: 3", "В наличии: 3"),
            (
                "Available to order: 7 — from 5 days",
                "Под заказ: 7 — от 5 дней",
            ),
        )

        for language, index in (("ru", 1), ("en", 0)):
            with self.subTest(language=language):
                self.client.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ] = language

                response = self.client.get(
                    reverse("catalog:product_list"),
                    {"search": "Atlas"},
                )

                self.assertEqual(response.status_code, 200)

                title = ("Products", "Товары")[index]
                self.assertContains(
                    response,
                    f"<title>{title}</title>",
                    html=True,
                )

                placeholder = (
                    "Search products...",
                    "Поиск товаров...",
                )[index]
                self.assertContains(
                    response,
                    f'placeholder="{placeholder}"',
                )

                page_text = " ".join(
                    strip_tags(response.content.decode()).split()
                )
                for pair in labels:
                    self.assertIn(pair[index], page_text)

                self.assertContains(response, self.product.name)
                self.assertContains(response, self.product.brand.name)
                self.assertContains(response, self.product.category.name)

                empty_response = self.client.get(
                    reverse("catalog:product_list"),
                    {"search": "nonexistent-product"},
                )

                self.assertEqual(empty_response.status_code, 200)
                self.assertContains(
                    empty_response,
                    (
                        "No products found.",
                        "Товары не найдены.",
                    )[index],
                )

    def test_product_detail_and_categories_are_translated(self):
        # Проверяем перевод страниц и сохранение исходных названий.
        labels = (
            ("Add to cart", "В корзину"),
            ("Brand:", "Бренд:"),
            ("Category:", "Категория:"),
        )

        for language, index in (("ru", 1), ("en", 0)):
            with self.subTest(language=language):
                self.client.cookies[
                    settings.LANGUAGE_COOKIE_NAME
                ] = language

                response = self.client.get(
                    reverse(
                        "catalog:product_detail",
                        kwargs={"slug": self.product.slug},
                    ),
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    f"<title>{self.product.name}</title>",
                    html=True,
                )

                page_text = " ".join(
                    strip_tags(response.content.decode()).split()
                )
                for pair in labels:
                    self.assertIn(pair[index], page_text)

                back_label = (
                    "Back to product list",
                    "Назад к списку товаров",
                )[index]
                self.assertContains(
                    response,
                    f'<a href="{reverse("catalog:product_list")}" '
                    f'class="btn btn-sm btn-outline-secondary">{back_label}</a>',
                    html=True,
                )
                self.assertContains(response, self.product.brand.name)

                categories_response = self.client.get(
                    reverse("catalog:category_list"),
                )

                self.assertEqual(categories_response.status_code, 200)

                title = ("Catalog", "Каталог")[index]
                self.assertContains(
                    categories_response,
                    f"<title>{title}</title>",
                    html=True,
                )
                self.assertContains(
                    categories_response,
                    ("View products", "Смотреть товары")[index],
                )
                self.assertContains(
                    categories_response,
                    self.product.category.name,
                )
