from html.parser import HTMLParser

from django.utils.html import strip_tags


def normalized_html_text(content):
    """Нормализует текст HTML для проверок подписей и сообщений."""
    if isinstance(content, bytes):
        content = content.decode()
    return " ".join(strip_tags(content).split())


class _FormInputParser(HTMLParser):
    def __init__(self, *, action, name):
        super().__init__()
        self.action = action
        self.name = name
        self.in_target_form = False
        self.values = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.in_target_form = attrs.get("action") == self.action
        elif (
            tag == "input"
            and self.in_target_form
            and attrs.get("name") == self.name
            and "value" in attrs
        ):
            self.values.append(attrs["value"])

    def handle_endtag(self, tag):
        if tag == "form":
            self.in_target_form = False


def form_input_value(content, *, action, name):
    """Читает единственный input нужной формы без привязки к порядку атрибутов."""
    if isinstance(content, bytes):
        content = content.decode()
    parser = _FormInputParser(action=action, name=name)
    parser.feed(content)
    if len(parser.values) != 1:
        raise ValueError(
            f"Expected one input {name!r} in form {action!r}; "
            f"found {len(parser.values)}."
        )
    return parser.values[0]
