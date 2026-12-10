from html.parser import HTMLParser
from urllib.parse import parse_qs, urlencode, urlsplit

from django.test import TestCase, override_settings
from django.urls import reverse

from shop_epower.catalog.models import ProductVariantGroup
from shop_epower.catalog.tests.helpers import (
    create_test_brand,
    create_test_category,
    create_test_product,
)


class LinkParser(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.links = []
        self.href = None
        self.text = []
        self.feed(content.decode())

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.text = []

    def handle_data(self, data):
        if self.href is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.links.append((self.href, " ".join("".join(self.text).split())))
            self.href = None


@override_settings(LANGUAGE_CODE="en")
class TestsProductReturnNavigation(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.brand = create_test_brand()
        cls.category = create_test_category()
        cls.products = [
            create_test_product(
                name=f"Atlas Switch + {index:02}",
                manufacturer_article=f"RETURN-{index:02}",
                brand=cls.brand,
                category=cls.category,
            )
            for index in range(25)
        ]
        group = ProductVariantGroup.objects.create(name="Switch variants")
        group.products.set(cls.products[:2])

    def test_list_detail_and_back_preserve_the_exact_list_url(self):
        catalog_url = reverse("catalog:product_list")
        queries = (
            {},
            {"category": self.category.slug},
            {
                "search": "Atlas Switch +",
                "category": self.category.slug,
                "brand": self.brand.slug,
                "sort": "name_desc",
                "per_page": 24,
                "page": 2,
            },
        )
        for query in queries:
            list_url = catalog_url + (f"?{urlencode(query)}" if query else "")
            with self.subTest(list_url=list_url):
                response = self.client.get(list_url)
                self.assertEqual(response.status_code, 200)
                product = response.context["products"][0]
                detail_path = reverse(
                    "catalog:product_detail", kwargs={"slug": product.slug}
                )
                detail_links = [
                    href for href, _ in LinkParser(response.content).links
                    if urlsplit(href).path == detail_path
                ]
                self.assertEqual(len(detail_links), 1)
                detail_url = detail_links[0]
                self.assertEqual(parse_qs(urlsplit(detail_url).query), {"next": [list_url]})

                detail_response = self.client.get(detail_url)
                self.assertEqual(detail_response.status_code, 200)
                back_links = [
                    href for href, text in LinkParser(detail_response.content).links
                    if text == "Back to product list"
                ]
                self.assertEqual(back_links, [list_url])
                returned_response = self.client.get(back_links[0])
                self.assertEqual(returned_response.status_code, 200)
                self.assertEqual(returned_response.wsgi_request.get_full_path(), list_url)
                self.assertEqual(
                    [item.pk for item in returned_response.context["products"]],
                    [item.pk for item in response.context["products"]],
                )

    def test_variant_links_keep_the_original_list_destination(self):
        list_url = reverse("catalog:product_list") + "?" + urlencode(
            {"search": "Atlas Switch +", "brand": self.brand.slug, "sort": "name"}
        )
        detail_url = reverse(
            "catalog:product_detail", kwargs={"slug": self.products[0].slug}
        )
        response = self.client.get(detail_url, {"next": list_url})
        self.assertEqual(response.status_code, 200)
        variant_path = reverse(
            "catalog:product_detail", kwargs={"slug": self.products[1].slug}
        )
        variant_links = [
            href for href, _ in LinkParser(response.content).links
            if urlsplit(href).path == variant_path
        ]
        self.assertEqual(len(variant_links), 1)
        self.assertEqual(
            parse_qs(urlsplit(variant_links[0]).query), {"next": [list_url]}
        )
        variant_response = self.client.get(variant_links[0])
        self.assertEqual(variant_response.status_code, 200)
        self.assertEqual(
            [
                href for href, text in LinkParser(variant_response.content).links
                if text == "Back to product list"
            ],
            [list_url],
        )

    def test_direct_and_unsuitable_destinations_fall_back_to_the_catalog(self):
        catalog_url = reverse("catalog:product_list")
        detail_url = reverse(
            "catalog:product_detail", kwargs={"slug": self.products[0].slug}
        )
        destinations = (
            None,
            "",
            "https://example.com" + catalog_url,
            "http://testserver" + catalog_url,
            "//example.com" + catalog_url,
            reverse("catalog:category_list"),
            detail_url,
            "http://[invalid",
            catalog_url + "#fragment",
        )
        for destination in destinations:
            with self.subTest(next=destination):
                query = {} if destination is None else {"next": destination}
                response = self.client.get(detail_url, query)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    [
                        href for href, text in LinkParser(response.content).links
                        if text == "Back to product list"
                    ],
                    [catalog_url],
                )
