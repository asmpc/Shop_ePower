# RU / ENG localization: quick reference

**English | [Русский](ru/localization-notes.md)**

Detailed plan: [PHASE 24](phase-24-ru-en-localization.md).

## Coverage

- Shared navigation, login, registration and account recovery.
- Catalog, cart, checkout, profile, invoices, balances and chat.
- Staff pages, order management, payments and suppliers.
- Templates, forms, help text, validation, messages and model/admin labels.
- Human-readable API errors, emails and PDF document labels.

Labels and messages are translated. Product names, comments, chat messages,
business details and other stored content retain the user's entered text.
Status codes, API keys, document numbers, currency codes and amounts stay unchanged.

## Language selection

`SiteLocaleMiddleware` reads the saved choice from a cookie. Without a valid
choice it activates Russian, even when the browser prefers English.
The RU / ENG switcher saves `ru` / `en` and returns to the current page with
its search, filter and pagination parameters.

## Translation mechanism

- Python `gettext()` translates a message when called.
- `gettext_lazy()` delays translation: use it for form fields, models and
  admin labels declared before the current request's language is known.
- In templates, `{% translate %}` handles a short string;
  `{% blocktranslate %}` handles a complete phrase with variables and plurals.
- `pgettext()` and `context` distinguish identical source words with different
  meanings, such as an open status and an action to open a page.
- Use whole phrases and named placeholders such as `%(order_id)s`, so the
  translator can change word order.
- Counts need singular/plural forms, defined by the catalog's `Plural-Forms` header.
  Avoid constructing translated sentences from separate fragments.

English source phrases are message keys. Russian translations live in
`src/locale/ru/LC_MESSAGES/django.po`. `compilemessages` produces the
`django.mo` file Django loads. These commands require GNU gettext, which is
installed in Docker. Image builds, web startup and CI compile the catalog.

## Emails, PDFs and numbers

The customer's language is captured during checkout before `on_commit`, passed
to Celery as `language=` and activated while the customer email is prepared.
The Celery process language therefore does not determine the customer's email.
Manager notifications always use Russian.

ReportLab PDFs use DejaVu Sans Unicode fonts and the active interface language;
labels, dates and displayed amounts follow that language.
JavaScript prices use `Intl.NumberFormat` with the page language.
Numeric input and JSON values keep their machine-readable representation:
for example, `unlocalize` removes local formatting from a template value.

## Updating translations and checking manually

From the repository root, with web running:

```bash
docker compose exec web python manage.py makemessages -l ru --no-wrap --ignore=tests
# Fill new translations in django.po, then:
docker compose exec web python manage.py compilemessages -l ru
docker compose exec web python manage.py migrate
docker compose restart web
docker compose restart celery_worker
```

The last command applies when the worker is running. Web startup also compiles
the catalog; restarting processes refreshes translations already loaded in memory.
Eight `localize_display_labels` migrations update display metadata only:
labels, help text and model names. Stored data and the database schema stay
unchanged. Run `migrate` before the manual check.

Check RU → ENG → RU on the same filtered page, forms and errors, a customer
email, the Russian manager email and a PDF containing Cyrillic text.
Existing English-text tests select `en` explicitly. New RU/EN checks share
test data and check meaningful content as well as successful responses.
Run the full suite from `src`: `poetry run python manage.py test`.
Record the full-suite and manual-check results separately.

Full autonomy was a temporary agreement; after localization we return to the
previous learning workflow with small steps and explanations.
