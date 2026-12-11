# PHASE 24 — RU/ENG Website Localization

**English | [Русский](ru/phase-24-ru-en-localization.md)**

Plan drafted on 2026-12-03 and saved to the repository on 2026-12-04.
Status: completed on 2026-12-10.
The user confirmed 1239 tests in 1645.142 seconds — OK.
The user confirmed manual RU/ENG acceptance and the final layout.
Russian is the default; English remains fully supported.
PHASE 23 is complete and published as `9497e98`; its historical full-suite
checkpoint was 1214 tests. The current full-suite result is 1239.

<a id="localization-next-session"></a>
<a id="phase-24-final-checkpoint"></a>

## Final phase checkpoint — 10 December 2026

Customer and staff sections are translated: profile/balances, orders/items, chat,
finances, receipts, assignments, cancellations, payouts, invoices, histories,
forms, messages, JavaScript, human-readable API errors and admin labels.
PDF labels and displayed dates/amounts follow the UI language; DejaVu Sans
supports Cyrillic. Product names, comments, party details, invoice item snapshots,
technical codes and financial values retain their original data.

The user confirmed background-email policy: customer email uses the checkout
language; staff notifications always use Russian. The customer language is
captured before `on_commit` and passed to Celery independently of worker locale.

Confirmed checks:

- 209 related tests passed in 315.167 seconds: config, accounts/chat and their
  APIs, new staff RU/ENG scenarios, notifications and PDF services.
- A second related run passed 238 tests in 226.505 seconds: staff orders,
  item addition, assignments, shipments, financial transactions, receipts,
  payouts, APIs and PDFs. The batches overlap and do not replace full regression.
- The user's first full run executed 1239 tests in 1895.981 seconds with 11 failures:
  implicit English in old assertions, counting the language switcher's `next`
  together with financial forms, and changed English cancellation-badge text.
- Explicit language scopes, per-financial-form return checks and cancellation
  badge context were fixed. English `CANCELLED` and the existing Russian text
  are preserved. All nine affected methods passed a focused rerun in 17.780 seconds,
  including the RU/ENG badge and concurrent spending checks.
- All six affected modules and config then passed together: 80 tests in 131.976
  seconds. Project-wide Ruff, migration consistency and `git diff --check` passed.
- The user confirmed the final full-suite rerun: 1239 tests in 1645.142 seconds — OK.
  This is the project's current full regression checkpoint.
- The supplier block passed another 36 tests in 1.251 seconds.
- The Russian catalog has 894 entries: no empty translations, duplicates, fuzzy
  markers or parameter errors. `msgfmt --check --check-format` and compilation passed.
- Project-wide Ruff and `makemigrations --check --dry-run` passed.
- All 47 HTML templates load without syntax errors.
- Russian and English PDFs passed content and visual review.
- Eight `localize_display_labels` migrations only change display labels, help
  text and model names. All 237 operations and SQL were checked: no schema/data changes.
- All eight migrations were applied in local `web`; web restarted, Django check
  passed and `migrate --plan` reports no pending operations.
- The user confirmed manual RU/ENG acceptance. Two final layout details were
  corrected afterwards: the two-line order-management label with its count on
  the right, and aligned money-search inputs when labels wrap. The assistant
  checked both languages in the browser; 2 existing tests passed in 1.869 seconds.
  No new tests were added for these cosmetic changes.
- The user rechecked and accepted the final layout. By the user's decision,
  PHASE 24 is closed; its changes are included in the phase checkpoint commit.
- The badge is updated to 1239. Updated CI execution is not yet confirmed.

[Brief notes: what changed and how localization works](localization-notes.md).

### After phase closure

Return to the previous learning workflow: small steps, scenario explanations,
user-entered edits and user-run checks. Translation maintenance and compilation
commands are retained in the [brief notes](localization-notes.md).

PHASE 25 — importing in-stock products and prices from 1C — remains deferred
until database access is available. The controlled test pilot follows in PHASE 26.

The original plan and intermediate checkpoints are retained below.
This section records the final phase result.

## Phase outcome

The website gains a **RU / ENG** switcher. Russian is the default;
English remains a complete supported version. The selected language applies
to customer pages and manager/administrator workflows.

Translate navigation, headings, buttons, forms, help text, filters, tables,
display statuses, success/error messages, confirmations, empty states,
pagination and operation histories.

## Language rules

- A new visitor without a saved choice sees Russian, including when
  their browser prefers English.
- An explicit ENG choice persists across requests and visits; choosing RU
  also persists. Internal language codes are `ru` and `en`.
- Switching preserves the current page, search/filter parameters,
  pagination and safe return context.
- Existing `/shop/...` and `/api/...` routes remain.
  Switching language neither submits a business form nor changes orders or funds.
- Use Django translation mechanisms and one set of templates.
  English source phrases are message keys; Russian translations live in
  catalogs. Support complete phrases, parameters and Russian plural forms.
- Translate displayed labels. Status codes, operation keys, document numbers,
  API field names, amounts and financial rules retain their meaning.
- Do not automatically translate product names, user comments, chats or other
  entered data. Multilingual product content is a separate capability.

## Work order

### 1. Inventory, terminology and tools

Inventory visible text in the current 46 HTML templates, Python forms,
view/service messages, model/admin labels, JavaScript, PDFs, emails
and notifications. Maintain a section checklist and a shared glossary.

Keep customer account, invoice, receipt, fund assignment, payout,
available funds, assigned prepayment and shipped debt distinct in Russian.

Initial state on 2026-12-03: English settings, static `lang`, no switcher
and no gettext in the Windows PATH. On 2026-12-04 the foundation is implemented;
gettext is available in the container, with compilation configured in Docker/CI.
Continue the remaining section and terminology inventory.
Explicitly plan language selection in existing English-text tests while
preserving their business-rule coverage.

### 2. RU/ENG foundation and shared interface

**Completed on 2026-12-07:** 19 related tests, Ruff and manual checks passed.

Configure both languages, Russian default behavior, language selection,
persistence and the active page `lang` attribute. Changing
`LANGUAGE_CODE` alone does not ensure the agreed Russian default:
browser-language precedence needs explicit handling.

Add RU/ENG to the navbar. Translate the base template, shared navigation,
login, registration, account recovery and common messages.
The complete RU → ENG → RU cycle must already work at this checkpoint.

### 3. Customer pages

Catalog implementation and related regression passed on 2026-12-09:
21 tests in 9.260 seconds, scoped Ruff and whitespace checks.
The cart block then passed 25 related tests in 12.177 seconds, cart Ruff
and whitespace checks. Checkout success and five rejection scenarios now
support RU/ENG. A related 112-test run had 111 passes; the remaining old
language-dependent assertion passed in isolation after its English scope
was made explicit. Next: profile and balances.

Translate catalog/search, product details, in-stock/on-order information,
cart/checkout, profile/balances, order lists/details, customer invoice/PDF
access and chat UI.

For each section, translate templates, field labels, help text,
validation errors and result messages together.
Check dates, numbers, amounts and plural forms in both languages.

### 4. Staff pages

Translate order/item editing, shipment confirmation, unpaid shipments,
invoices/history, financial accounts, the money-movement journal,
receipts, assignments, cancellations and payouts.

Check expanding forms, confirmations, actor/comment/time history,
filters and return navigation. Cover the remaining staff sections found
during inventory and custom Django admin labels/messages.

### 5. PDFs, emails and notifications

Translate document labels and verify PDF Cyrillic rendering and fonts.
Original invoice line snapshots, amounts and numbers must remain intact.

Review email/notification subjects and bodies, including background tasks.
Before implementation, define recipient-language behavior so a background
message cannot accidentally inherit the manager's language.
Include visible JavaScript messages and human-readable API errors;
keep technical API fields and codes unchanged.

### 6. Verification of completed blocks

Reuse shared fixtures and compact groups of checks.
Test new switcher behavior and meaningful section workflows;
do not add a separate test for every translated button.

Preserve existing business tests. Set the language of text assertions
explicitly; independently test the real Russian default rather than
masking it with English settings used by older tests.

After each completed block, run related checks and manually inspect RU/ENG.
At the end, audit untranslated text, run the full suite, Ruff,
migration/whitespace checks and catalog compilation in Docker/CI.

### 7. Documentation and closure

Update both README versions and phase plans, document translation editing
and compilation, and record final evidence. Prepare the checkpoint commit
after manual customer and staff workflow verification.

## Acceptance criteria

- New visitors see RU; an explicit ENG choice persists.
- Language switching is available throughout the website and retains context.
- All listed customer and staff sections support RU/ENG; technical identifiers
  and entered data are not treated as missing translations.
- Errors, confirmations and dynamic forms follow the selected language.
- Russian renders correctly in the UI and PDFs; longer labels do not break
  buttons or narrow-screen layouts.
- Catalogs compile reproducibly in development and CI/Docker.
- Manually verify catalog → cart → order → staff processing → receipt →
  assignment → shipment, plus cancellations and payouts.
- Checks confirm unchanged financial behavior and permissions.

## Current checkpoint — 4 December 2026

Language switching and navbar translation are implemented:

- `SiteLocaleMiddleware` selects a supported cookie language or Russian by
  default; browser preferences do not change this priority.
- Languages are `ru/en`; the choice persists for one year. POST switching uses
  Django's standard `/shop/i18n/setlang/` handler and retains the URL/query.
- `base.html` renders the active `lang`; RU/ENG is at the far right of the navbar.
- Navbar labels cover guests, customers, managers and administrators.
  The first catalog is `src/locale/ru/LC_MESSAGES/django.po`.
- GNU gettext 0.23.1 is installed in the container. Source `.po` files are tracked;
  compiled `.mo` files are excluded from Git and Docker build inputs.
- Dockerfile runs `django-admin compilemessages -l ru`. Compose also compiles
  before web startup because the source bind mount hides image files;
  worker and beat wait for web readiness.
- CI installs gettext and compiles catalogs before Django checks.

Confirmed evidence on 2026-12-04:

- User: `config.tests` — **4 tests in 0.093 seconds**, OK, without a test database.
- User: manual RU/ENG switching and navbar translation checks passed.
- Reading the catalog in a standalone container from the built image returned
  «Каталог»; `docker compose config --quiet` passed.
- The single Ruff I001 finding (an extra blank line after imports) was fixed
  manually by the user; a repeat Ruff result has not yet been recorded.

A new full-project run and an updated CI execution have not been confirmed.
The latest full regression baseline remains PHASE 23's 1214-test result.

Home, login, registration and password-recovery pages are translated.
The obsolete `login-template` link is replaced with `accounts:login`.
The missing email template is added; the new-password page distinguishes
valid and invalid links through Django's standard `validlink` flag.

## Day-end checkpoint and next session — 4 December 2026

Historical checkpoint: its shared-interface verification finished on
2026-12-07. See the [current resume point](#localization-next-session).

The latest user-confirmed GREEN is the existing
`TestsFrontendAuth.test_user_can_reset_password`, extended manually.
One fixture user serves both languages. The scenario covers:

- recipient, subject and RU/ENG body in the test locmem email backend;
- the actual emailed link and `accounts:password_reset_confirm` route;
- translated form title and both new-password fields;
- form submission at its final URL, completion redirect and actual password change;
- rejection of the old link after password change, a translated explanation
  and absence of the new-password input.

Lazy Email form labels and the cart-repricing success message are implemented.
The catalog also includes 32 cart/catalog model labels. The final static review
found 0 empty translations outside metadata, 0 duplicate keys and 0 fuzzy entries.
This applies to currently extracted phrases; remaining website sections still
need marking and translation.

A combined run and a repeated Ruff result after these changes are not confirmed.
The earlier 4-config-test checkpoint is historical; a public-page test was added
after it. No new combined/full-project count or successful updated CI run is claimed.

The user stopped for rest after GREEN. No more application changes or checks
are requested today.

### Start of the next session

1. Run one related batch from `src`:

   ```powershell
   poetry run python manage.py test `
       config.tests `
       shop_epower.accounts.tests.test_frontend_auth `
       shop_epower.accounts.tests.test_login_workflow `
       shop_epower.accounts.tests.test_register_workflow `
       shop_epower.accounts.tests.test_register

   poetry run ruff check config shop_epower/accounts
   ```

   Full accounts coverage also includes profile/balances, which are not yet
   translated. Review outdated language expectations as a group: explicitly
   select English in affected older tests while independently preserving
   the real Russian-default check. Do not weaken financial or amount assertions.
2. Manually check RU/ENG login, registration, required-field/errors and password
   recovery, including a used link. Development emails currently go to web's
   console; the test uses locmem. Record the shared step-2 result afterward.
3. Start step 3 with catalog list/search/filters → product details → stock/on-order.
   Translate complete blocks and use compact checks. Cart/checkout,
   profile/balances, customer orders and chats follow. The remaining
   `Profile updated successfully.` message and LegalProfileForm error belong
   to the later profile block.

Background emails, remaining documents/PDFs, staff sections and final full
regression remain in their later plan steps.

## Shared interface verified — 7 December 2026

Historical checkpoint: the catalog batch below was implemented and verified
on 2026-12-09. See the [current resume point](#localization-next-session).

Step 2 is closed. The user confirmed the related batch:

- **19 tests in 8.627 seconds — OK**: `config.tests` and accounts modules
  `test_frontend_auth`, `test_login_workflow`, `test_register_workflow`,
  `test_register`.
- `poetry run ruff check config shop_epower/accounts` — All checks passed.
- The manual shared-interface RU/ENG workflow passed. Password recovery used
  the actual emailed link: the new password works, while reopening the old
  link displays the explanation and a way to request a new link.

The console backend printed MIME/Base64, so the link was decoded locally.
This was email output formatting; sending settings were not changed.

This is related shared-interface verification. A fresh full-project run and
execution of the updated GitHub Actions workflow remain unconfirmed; the
latest full baseline remains PHASE 23. Profile/balances and other areas are
translated in their later blocks. The user stopped after successful manual
verification today; catalog implementation has not started.

### Next session — begin catalog

1. Explain one compact RU/ENG product-list scenario and have the user manually
   add/extend its test with shared fixtures. Cover the list's own heading,
   search/filters, inventory and empty results. The already translated navbar
   word Catalog alone does not establish product-page localization.
2. After RED, translate the list and shared card/inventory/pagination components:
   `product_list.html`, `includes/product_card.html`,
   `includes/product_inventory.html`, `includes/pagination.html` under
   `src/templates/catalog/`.
3. After GREEN, verify the completed block, then extend the approach to product
   details. Reuse catalog/supplier helpers and shared fixtures rather than
   introducing a separate check for every label.

Preliminary read-only findings:

- the search parameter is `search`, not `q`; brand/category filters use slugs;
- `product.inventory` is attached by the view, not a persistent Product field;
- SupplierProduct supplies stock; distinguish own stock and external suppliers;
- translate page/category/lead-time phrases with parameters and use plural
  forms for days;
- product/brand/category names and descriptions remain entered data. Preserve
  currency codes, GET parameters, sort values, exchange-rate JSON and machine
  numeric formatting in `data-base-price`;
- do not repeat the unchanged shared-interface batch without a reason.

Keep the learning workflow: explanation → user manually edits the test → RED
→ explained manual implementation → GREEN. Ready-made patches require a
specific user request.

## Catalog related regression passed — 9 December 2026

Historical checkpoint: the cart block below was completed later the same day.
See the [current resume point](#localization-next-session).

Implemented RU/ENG product lists, search/filter labels, product cards, category
lists, public inventory and pagination. Product details also translate the
staff supplier table and cost summary. Page/category phrases use parameters;
lead times have separate plural keys for “from N days” and “N days”. Visible
JavaScript currency errors use escaped translations. Entered names,
descriptions, currency codes, query values and machine price data are preserved.

Two compact methods in `catalog/tests/test_catalog_translations.py` share
`setUpTestData` and existing catalog/supplier helpers. They cover RU/ENG lists,
stock, empty search results, product details and categories. Older English stock
assertions explicitly select English in `TestsProductListInventory` and the two
affected order-item addition methods; their quantity and business assertions
remain intact.

Confirmed by the user:

- **21 tests in 9.260 seconds — OK**: all `shop_epower.catalog` tests plus
  `TestsManagerOrderItemAdditionViews.test_product_search_displays_own_and_supplier_stock`
  and `test_product_selection_preserves_batch_and_displays_inventory`.
- Ruff passed for `shop_epower/catalog` and
  `shop_epower/orders/tests/test_order_item_addition_views.py`.
- `git diff --check` reported no whitespace errors; LF/CRLF notices remain.

The Russian catalog was repaired at the user's explicit request: empty/fuzzy
translations, duplicated plural keys, placeholders and PO comment ordering were
reviewed. GNU `msgfmt --check-format` validation passed without saving a `.mo`.
The user then regenerated/compiled the catalog and confirmed GREEN before the
related batch. This one-off repair does not change the manual learning workflow.

This is related regression, not a new full-project result. The README badge
remains at the last full 1214-test baseline. A fresh full suite and the updated
CI execution remain later checks. Keep manual RU/ENG inspection of filters,
pagination, public details and staff supplier/cost blocks in the UI checklist;
the last report specifically supplies automated-test, Ruff and whitespace evidence.

### Continue with cart and checkout

1. Explain one compact RU/ENG cart scenario using shared fixtures and existing
   helpers. Cover empty/populated states, add/remove/clear notices, totals,
   checkout labels and unchanged product names/option values. The user manually
   adds the test and runs only that test for RED.
2. Translate the cart template, related result messages and quantity validation
   together. Preserve currency snapshots, quantities and business operations.
   Check the empty-cart JavaScript guard when reviewing the dynamic form.
3. Cover checkout validation/messages through existing tests, compile translations
   and run the relevant cart/checkout batch after the new behavior is GREEN.
4. Continue with profile/balances, customer orders and chats; staff workflows,
   PDFs, background-message language policy and final full verification follow
   in the agreed order. Unchanged catalog/shared-interface batches need no repeat.

## Cart and checkout checkpoint — 9 December 2026

Cart headings, totals, empty state, actions and embedded checkout form labels
are translated. Add/remove/clear notices and the cart service's two quantity
errors use request-time gettext. The service model import is absolute.
The online-payment warning script exits when its elements are absent on an
empty cart. Option values, routes, currency/price snapshots and calculations
are preserved; the new workflow checks RU `20,00` and EN `20.00` rendering.

One method, `TestsCartTranslations.test_cart_workflow_is_translated`, reuses
`setUpTestData` and existing product/supplier helpers. For each language it
checks empty cart → add two items → totals/checkout labels → remove one → clear.
It also verifies original product data, option codes and snapshots. No new
fixture user or financial account is needed for this guest-cart workflow.

After a manual PO replacement left 17 old entries before the filled block,
msgmerge/msgfmt stopped and the old `.mo` remained active. At the user's explicit
request, the obsolete block was removed. The resulting catalog has 142 unique
entries, no empty translations/fuzzy flags and matching parameters. GNU gettext
compiled it successfully; all 142 compiled entries were checked against source,
including plural examples. Web was restarted successfully and became Healthy.
The user then confirmed the workflow test GREEN. This repair was a specific
exception; the manual implementation/test learning workflow remains in force.

The user confirmed the related batch:

- **25 tests in 12.177 seconds — OK**: `shop_epower.cart.tests`,
  `api.cart.tests.test_cart_api`, `shop_epower.orders.tests.test_checkout_views`.
- `poetry run ruff check shop_epower/cart` — All checks passed.
- `git diff --check` passed; only LF/CRLF notices remain.

### Checkout success, rejections and related regression

The existing successful-checkout test creates one order and opens its result
page in RU/ENG. The template translates title, heading, the actual order number
and navigation; `unlocalize` keeps the identifier free of number grouping.

One new `test_checkout_rejections_are_translated` method reuses existing setup
for five ordered cases: incomplete profile, unavailable online payment,
shipping with on-receipt payment, missing personal account and insufficient
stock. A fresh client per language sends POST without following redirects and
checks the prepared message. Assertions retain the cart, item quantity/price/
currency snapshot and stock, with no Order, Payment or Invoice created.

Checkout view and service errors use gettext; Personal/Legal account errors
are complete static phrases. Stock errors use `%(product)s` with `params` and
the original product name. Checkout now displays `error.messages` so parameters
are interpolated. The delivery/payment validator is translated too. Source PO
review found 155 entries, no duplicates/empty translations/fuzzy flags and
matching placeholders; GNU `msgfmt --check-format` validation passed. The user
compiled translations and confirmed both updated view scenarios GREEN.

Related regression reported by the user:

- The **112-test run in 86.176 seconds** covered checkout views/services/API,
  payment validators, item-editing services and item-addition view/API workflows.
  **111 passed; one failed** because an old required-field assertion expected
  English while Django returned Russian.
- Adding method-level English scope to
  `TestsManagerOrderItemAdditionViews.test_confirmation_requires_common_reason`
  preserved its validation/business checks. The user confirmed the isolated
  rerun passed. All 112 cases are therefore accounted for across the combined
  run and this targeted rerun; a second all-112 passing run is not claimed.
- Ruff passed for `shop_epower/orders`,
  `shop_epower/payments/services/validators.py` and `api/orders` in the combined
  run. `git diff --check` passed with LF/CRLF notices only. The final change was
  one test-language decorator using an already present import.

Old English assertions explicitly select English in two checkout classes and
the affected stock/required-field methods. New RU/ENG view tests retain both
languages. No financial or stock checks were weakened.

Manual RU/ENG UI inspection remains on the checklist: cart operations, shipping
fields/payment restriction, refusal messages and successful checkout links.
These are related automated checks; no new full-project run or updated CI
execution is claimed. The README full-test badge remains at 1214.

### Continue with profile and balances

1. Extend existing `TestsProfileBalances.test_profile_displays_personal_account_balances`:
   perform receipt 100 and assignment 60 once, then inspect RU/ENG profile
   headings, account captions, edit link and 40/60/0 amounts. Check Decimal
   values separately from RU/EN number formatting; retain original user data.
2. Translate `accounts/profile.html` and the complete Personal account / Legal
   account phrases. Keep financial-account types distinct from invoice labels.
3. Then cover `accounts/profile_edit.html`, UserProfileForm/LegalProfileForm
   labels, required-field errors and the profile-update notice through existing
   profile-edit scenarios. Preserve safe return context and validation rules.
4. Choose explicit English only for old text assertions that need it. After
   GREEN, run the affected accounts batch once. Customer orders and chats,
   staff workflows, PDFs, background-language policy and final full verification
   remain in their agreed order. Unchanged catalog/cart batches need no repeat.

## Editing translation catalogs during development

Run from `D:\Shop_ePower`, using the web container's gettext tools:

```powershell
docker compose exec web python manage.py makemessages -l ru --no-wrap --ignore=tests
```

This extracts marked phrases and updates the existing `.po` catalog.
Edit the existing entry for each key; pasting a second copy creates a duplicate
that prevents compilation. Complete suggested translations before removing
`fuzzy`, and preserve named parameters. If extraction/compilation fails, repair
the source before restarting web: its startup command also compiles catalogs.
After repair, `docker compose up -d --wait web` restores an exited web service.
After filling new `msgstr` entries:

```powershell
docker compose exec web python manage.py compilemessages -l ru
docker compose restart web
```

The compiled file is available in the shared `src` to local Poetry tests.
Image builds use `django-admin` without application settings, secrets or a
database connection. Background emails now follow the language policy described above.

## Following phases

- **PHASE 25:** deferred import of in-stock products and prices from 1C.
  Contract, configuration, price types and connectivity resume when the
  existing database is accessible.
- **PHASE 26:** a controlled internet test pilot without real sales
  or live external payments.

This order replaces the previous numbering of future phases 24/25.
Localization does not depend on 1C access.

By explicit user request, the assistant completed full localization, test
preparation and the brief notes. This was a temporary PHASE 24 exception;
the user completed final full regression. The previous learning workflow resumes:

Application code, tests, migrations, Ruff and Git remain user-run;
the assistant reads, explains and maintains agreed documentation. For new
implementation or test development, explain the scenario and exact manual
edits; the user enters them and runs the check. Review RED together, explain
and manually implement the fix, then confirm GREEN. Ready-made patches and
assistant application/test edits require a specific user request. A one-off
corrective patch does not change this standing learning workflow.
