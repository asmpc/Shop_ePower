from urllib.parse import urlsplit

from django.urls import reverse


def get_safe_catalog_return_url(candidate):
    """Возвращает исходный список каталога с его поиском и фильтрами."""
    default_url = reverse("catalog:product_list")
    if not candidate:
        return default_url

    try:
        parsed = urlsplit(candidate)
    except ValueError:
        return default_url

    if (
        parsed.scheme
        or parsed.netloc
        or parsed.fragment
        or parsed.path != default_url
    ):
        return default_url

    return candidate
