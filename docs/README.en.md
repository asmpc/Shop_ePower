<div align="center">

# ⚡ Shop_ePower

**[Русский](../README.md) | English**

### A modular B2B/B2C platform for electrical equipment

A Django platform being developed for wholesale and retail workflows:
**catalog → cart → checkout → stock reservation → manager workflow → notifications → history**

<br>

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-API-A30000)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-5.6-37814A?logo=celery&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Automated_Tests-1235-success)
[![Shop_ePower CI](https://github.com/asmpc/Shop_ePower/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/asmpc/Shop_ePower/actions/workflows/ci.yml)


</div>

---

**1235 tests passed on 2026-12-11 in 1093.464 seconds.**
Project-wide Ruff, `makemigrations --check --dry-run` (No changes detected)
and `git diff --check` passed; only LF/CRLF warnings remain.

PHASE 23 implementation and acceptance checks are complete.
The result is committed and published as `9497e98`.
[Phase result and the next step](phase-23-deposits-and-order-settlement.md#phase-23-final-checkpoint).

Completed: [PHASE 24 — RU/ENG, Russian by default](phase-24-ru-en-localization.md).
Customer/staff sections, forms, messages, histories, admin labels, PDFs and
emails are translated. Customer email uses the checkout language; staff
notifications use Russian. Catalogs compile in Docker/Compose/CI.
Full regression on 2026-12-10: **1239 tests passed**. PDF visual review,
Ruff and migration consistency passed. The user confirmed manual RU/ENG acceptance.
The phase closed on 2026-12-10 after acceptance of the final layout.
[Phase result](phase-24-ru-en-localization.md#phase-24-final-checkpoint) ·
[Localization notes](localization-notes.md).
1C work is deferred to PHASE 25 until database access is available.
Initial scope: in-stock products and prices from 1C to Shop_ePower.

## 🚀 Project Overview

**Shop_ePower** is a Django platform for wholesale and retail electrical equipment sales, developed through small, tested changes.

Rather than being a simple online store, Shop_ePower is evolving into a modular business platform. Independent business domains cooperate through well-defined services, allowing the system to grow without large-scale rewrites.

The platform includes catalog and supplier inventory, stock reservation, order processing, payment status and invoice workflows, customer support chat, REST APIs, customer financial accounts, asynchronous notifications and Docker infrastructure.

PHASE 22 established the financial core. PHASE 23 now includes order-to-account
linking, checkout without automatic payments, multiple receipts per order,
an atomic receipt-credit service, and order-based invoices with cancellation
and retained history. Pre-shipment fund-assignment services use FIFO deposit
sources and support whole-assignment release and automatic release on
authorized order cancellation. Atomic full-shipment settlement is now connected
to website/API completion. Post-shipment assignment/removal services are also
implemented. Staff website receipt registration, assignment and cancellation
forms and the corresponding API actions are connected. Customers can view
available funds, assigned prepayment and debt separately for their own accounts
on the profile page and through the API. The staff shipped-unpaid list now
provides per-order debt, search, pagination and retained return links.
Cash/bank payouts are implemented on the website and through the API,
with a combined Payments journal. Payment website routes use `/shop/payments/`.
The priority path is completed PHASE 23 → RU/ENG localization → minimal
1C integration → a controlled online test pilot without real sales or live payments.

---

## 🎯 Project Vision

The long-term vision is to evolve Shop_ePower into a complete business platform combining:

- e-commerce;
- inventory management;
- customer financial accounts;
- reverse logistics;
- ERP integrations;
- real-time communication;
- scalable cloud-ready architecture.

See the [development roadmap](roadmap.md) for completed phases, current work and deferred capabilities.

---

## 🔥 Business Workflow

```text
                              CUSTOMER
                                  │
                                  ▼
                         PRODUCT CATALOG
                                  │
                                  ▼
                          SHOPPING CART
                                  │
                                  ▼
                              CHECKOUT
                                  │
                                  ▼
                          ORDER CREATION
                                  │
              ┌───────────────────┼───────────────────┐
              ▼                   ▼                   ▼
      STOCK RESERVATION     MANAGER WORKFLOW     CUSTOMER CHAT
              │                   │
              ▼                   │
       SUPPLIER STOCK             │
                    ┌─────────────┼───────────────────┐
                    ▼             ▼                   ▼
            OPTIONAL INVOICE  RECEIPT SERVICE     NOTIFICATIONS
                    │             │
                    ▼             ▼
             PDF + HISTORY   PAYMENT + ACCOUNT CREDIT
```

Checkout records the customer's financial account and payment preference,
but creates no payment or invoice. An invoice is an optional document issued
from the order, not proof of payment. The implemented receipt service records
actual office or bank funds as a confirmed payment and account credit in one
atomic operation; staff website and API registration are connected.
The implemented pre-shipment assignment service separately reserves an
explicit amount for an order from eligible FIFO deposit portions, without
creating debt. Whole-assignment release and authorized order cancellation
restore available funds while preserving history. Staff assignment/cancellation
forms and receipt/assignment/cancellation API actions are connected.
Full shipment creates its obligation and applies only previously assigned funds;
receipt or invoice creation does not automatically assign funds or settle debt.

---

## ✨ Key Features

<table>
<tr>
<td width="50%" valign="top">

### 🛍️ Product Catalog

- Categories and brands
- Product image gallery
- Product variants
- Search, filtering and sorting
- Pagination with preserved filters
- Dynamic pricing
- BYN, RUB and USD display
- Public inventory information
- Own-stock and supplier-stock separation
- Supplier lead-time display

</td>
<td width="50%" valign="top">

### 👤 Customer Accounts

- Email-based authentication
- Customer, manager and administrator roles
- Customer profile management
- Individual customer support
- Legal entity profile support
- Explicit personal account creation during registration
- Legal account creation and tax-ID snapshot validation
- Profile completeness validation
- Secure redirect back to the original workflow
- JWT authentication for REST API

</td>
</tr>

<tr>
<td width="50%" valign="top">

### 🛒 Shopping & Checkout

- Persistent shopping cart
- Cart merge after authentication
- Price snapshots
- Checkout validation
- Required existing personal or legal financial account
- Payment preference stored on the order; no automatic payment or invoice
- Pickup and shipping workflows
- Delivery provider and address
- Customer and delivery comments
- Guest checkout onboarding flow
- Temporary online-payment restriction

</td>
<td width="50%" valign="top">

### 📦 Order Management

- Order status workflow
- Persistent link to the owner's financial account
- Customer data snapshots
- Legal entity snapshots
- Automatic stock reservation
- Oversell protection
- Manager order processing
- Inline pre-shipment quantity reduction/removal with required reasons,
  total recalculation, stock release and audit history
- Batch product addition with one shared reason and atomic saving
- Customer-price and stock previews; search, selection, pagination, errors
  and exclusions preserve staged rows and the shared reason
- Delivery updates
- Controlled cancellation workflow
- Reservation rollback after cancellation
- Pre-shipment fund-assignment services with traceable FIFO deposit portions
- Whole-assignment release and automatic fund release on authorized cancellation
- Customer and manager order views
- Paginated lists with preserved filters and return links
- New and processing orders shown by default; history through explicit filters

</td>
</tr>

<tr>
<td width="50%" valign="top">

### 💳 Payments & Invoices

- Multiple payment receipts per order
- Service for confirmed office/bank receipts with atomic, idempotent account credits
- Separate checkout preference, actual receipt and invoice workflows
- Online method retained in the model; live provider integration deferred
- Active Payment statuses: paid and cancelled; the default is PAID
- Immutable status history; legacy pending/mock values remain readable as archive data
- Legacy mock pages and status-change/reset actions removed
- Receipt correction requires a reason and a financial transaction
- Invoice issuance from an order without a payment
- One issued invoice per order, enforced by a database constraint
- Cancellation and reissue with retained documents and distinct numbers
- PDF generation with ReportLab
- Owner-checked client invoice data/PDF access without a payment
- Invoice issuance and cancellation by managers and administrators on the website and API
- Required cancellation reason, actor and time
- Staff invoice history: pages of 20, PDF links and preserved return context
- Staff payment search by order, transaction ID or customer email
- Paginated staff payment results loaded after a search or filter

</td>
<td width="50%" valign="top">

### 💬 Communication

- Order-created email notifications
- Asynchronous Celery delivery
- Automatic retry and backoff
- Customer–manager chat rooms
- Free-room manager workflow
- Manager assignment
- File attachments
- Unread counters
- Customer room closing
- Paginated room lists with preserved filters and return links
- Closed rooms with unread messages remain visible to the relevant recipient

</td>
</tr>

<tr>
<td width="50%" valign="top">

### 🏢 Suppliers & Inventory

- Internal warehouse support
- External supplier support
- Supplier products
- Supplier prices and currencies
- Active/inactive inventory records
- Public inventory aggregation
- Detailed manager inventory
- Minimum lead-time calculation
- Multi-source stock reservation

</td>
<td width="50%" valign="top">

### 🔌 REST API

- Django REST Framework
- JWT login, refresh and logout
- Swagger / OpenAPI documentation
- Catalog endpoints
- Supplier endpoints
- Client order endpoints
- Manager order endpoints
- Client payment endpoints
- Manager payment actions
- Payment history endpoints
- Invoice and PDF endpoints
- Order-based invoice creation and role-checked cancellation
- Client invoice data/PDF endpoints addressed by invoice ID, not payment ID

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### 💰 Customer Financial Core

- Separate personal and legal customer accounts
- Available funds and debt balance projections
- Customer profile/API balances: available funds, assigned prepayment and debt,
  separate by personal/legal account and each account's currency
- Account status lifecycle with audit history
- Atomic ledger creation and balance updates with account locking
- Idempotent operation keys and conflicting-retry validation
- Core services for deposits, debt, fund assignment, allocations, refunds and reversals
- Order-assignment and deposit-source records with positive-amount/uniqueness constraints
- Pre-shipment assignment and reversal-based release without creating debt
- Validation of amounts, actor information and resulting balances
- Read-only Django admin and staff website finance pages
- Account search, transaction journal and paginated account history
- Daily shipped-unpaid orders: per-order debt, email/order-number search,
  20 rows per page and retained return links
- A direct Unpaid shipments link and a Finances menu for payments, accounts and journal
- Explicit account creation and legal-profile updates through services

Confirmed manual receipts can credit the account through an atomic service.
Pre-shipment assignment and whole-release services retain source portions
and append-only reversal history; staff and customer order cancellation
release active assignments under their existing order permissions.
Full-shipment settlement is connected to the existing completion action.
Post-shipment assignment/removal services now settle and restore the selected
shipment's debt while preserving `COMPLETED`, receipts and audit history.
The staff website receipt form records actual office/bank funds without
automatic assignment. Assignment/cancellation forms and paginated history are
connected, together with the corresponding API actions. Customer balances are
available on the website profile and through the API. Actual manual cash/bank
payouts are connected to the website and combined Payments journal with author
and Returned status; payout API actions are also implemented.
The core refund service is not a real money-out payout workflow.

</td>
</tr>
</table>

---

### Manual payouts: website, service and API — 2026-11-18

Implemented: `PAYOUT`, `CustomerPayout`, `CustomerPayoutSource` and
`record_manual_account_payout()`. Partial cash/bank payouts use free deposit
portions in LIFO order. Active order assignments, previous payouts and reversed
deposits are excluded. Order assignments retain FIFO and now subtract paid-out
portions. A receipt used for a payout cannot be cancelled as erroneous.
Required reason, actor, zero-debt rule, balance limits, replay protection and
atomic rollback are covered by the user's scoped tests; related modules and
Ruff passed. The user applied the migrations to the website database.
Website payouts are implemented with amount, cash/bank method, required reason,
stable operation key and preserved return context. Staff Payments combines
receipts and payouts with author, Paid / Returned / Cancelled status filtering,
search-first loading and shared chronological pagination (20 entries).
The redundant Movement type input and selector argument are removed.
On 2026-11-17 the user confirmed all 73 related tests, scoped Ruff and whitespace
checks passed, including mixed pagination and the initially hidden history.
Manual success and debt-refusal checks passed.
Full-project regression passed on 2026-11-17: **1107 tests in 1293.752 seconds**.
Project-wide Ruff passed.

The payout API is implemented: `POST /api/payments/manage/accounts/{account_id}/payouts/`.
Managers and administrators confirm payouts through the shared service; the response
includes Returned, author, reason and operation key. Coverage includes permissions,
required fields, debt/balance refusals, replay without duplicate debits and key conflicts.
A missing account returns 404; invalid amounts (including precision/overflow boundaries)
and unsupported methods return 400 without changing balances or history.
On 2026-11-18 the user confirmed all **120 payment API tests in 150.844 seconds**,
including 13 payout tests; Ruff `api/payments` and `git diff --check` passed
(with LF/CRLF warnings only). This is scoped regression, not a new full-project run.
Payment website routes now use `/shop/payments/`; the `payments` namespace
and `/api/payments/` API routes are preserved. Three hard-coded mock paths were updated.
On 2026-11-18 the user confirmed the existing mock-payment tests, payment/finance
modules, staff order-detail tests and payout API tests, scoped Ruff, Django system
checks and `git diff --check`. The journal and return links preserving account/order
filters were also verified manually.
New invoice snapshots are implemented; 0018 is applied and a new invoice PDF
is manually verified; 454 related tests passed. Subsequent editing progress is recorded below.

```mermaid
flowchart LR
    A[CustomerAccount] --> D[AccountTransaction: DEPOSIT]
    A --> T[AccountTransaction: PAYOUT]
    T -->|1:1| P[CustomerPayout]
    P -->|1:N| S[CustomerPayoutSource]
    S -->|N:1| D
```

The outgoing transaction retains author, reason, currency and balance snapshots.
The payout records its amount and actual cash/bank method; each source records
the portion taken from a deposit. Original receipts retain their historical method
and status. A payout may use several deposits; a deposit may fund several payouts.

### Invoice line snapshots — implemented, 2026-11-18

`InvoiceItem` is implemented with an invoice reference, product name, quantity,
unit price, line total and currency. The shared issuance service atomically saves
the invoice and copied lines; PDFs read `invoice.items`. Order changes do not
change these values. Cancelled invoices retain their original lines, while a
reissued invoice receives independent snapshots of the revised order.

```mermaid
flowchart LR
    O[Order] -->|1:N| L[OrderItem]
    O -->|1:N| I[Invoice]
    I -->|1:N| S[InvoiceItem]
    L -.->|copy at issuance| S
    S --> P[PDF]
```

The dotted arrow is data copying, not a foreign key to an order line.
The user confirmed the related service/PDF modules, Ruff and migration-state
checks; reissue and rollback after saving the first line also passed individually.
Migration `0018_add_invoice_item` is applied to the development database;
on 2026-11-18 the user confirmed issuing a new invoice and its PDF through the website.
Agreed on the same date: all data are demonstration data; no legacy invoice
backfill migration is needed. Old invoices without snapshots still have no product rows in
their PDFs; they will not be populated automatically.

Checkpoint 2026-11-18: **454 related tests passed in 425.268 seconds** —
payments, payment APIs and staff order-detail tests. Project-wide Ruff and
`git diff --check` passed (LF/CRLF warnings only). This is scoped regression;
the full-project run reported at that checkpoint was 1107.

### Item-change history and editing services — 2026-11-22

`OrderItemChange` is implemented: order, employee, time, reason, change type,
original line ID and snapshots of name, price, quantities and order totals.
`reservations_before` and `reservations_after` store source/quantity snapshots
as JSON. Deleting a line and its live reservations preserves the history entry.

```mermaid
flowchart LR
    C[OrderItemChange] -->|order| O[Order]
    C -->|changed_by| U[User]
    L[OrderItem] -.->|line snapshot| C
    R[OrderStockReservation] -.->|before/after JSON| C
```

Solid arrows are history foreign keys; dotted arrows are data copying.
`order_item_id_snapshot` stores a number, so deleting the line does not remove history.
Migration `0023_add_order_item_change` is applied to the website database in `web`;
the user confirmed successful manual checks on 2026-11-23.
As of 2026-11-22 three services are implemented:
`reduce_order_item_quantity()`, `remove_order_item()` and `add_order_item()`.
They check staff access, PROCESSING, no recorded shipment/issued invoice and
a required reason; stock reservations, totals and history commit atomically.

Addition always creates a separate price batch, even when prices match.
Recalculate supplier pricing with currency/markup, then apply the order owner's
price category. Compare `confirmed_unit_price` with that calculation; changed
prices require confirmation again. Missing current supplier prices reject addition.
Example: retain the original seven units at 100, add five at 130 with independent
reservations, and obtain total 1350. A 10% customer discount gives new price 117
and total 1285; the manager's category does not determine the customer's price.
Addition preserves assigned and available funds, creates no pre-shipment debt,
and does not assign money automatically.

Reduction/removal affects only the selected line/reservations; other batches
retain their price and quantity. The last line is protected; use order cancellation.
Excess prepayment is released in LIFO order through reversal and a smaller
assignment retaining original sources. Actual receipts and original history remain;
correction keys include the OrderItemChange ID.
ADDED/REDUCED/REMOVED history preserves snapshots, employee and reason.

The user confirmed **130 related tests in 89.038 seconds on 2026-11-22**:
42 history/editing tests (41 service, one model), 40 assignment, 19 shipment,
eight checkout, one reservation and 20 pricing tests. Order-module Ruff and
`git diff --check` passed; migration-state checks passed at an earlier checkpoint.
Coverage includes edit permissions/restrictions, changed prices, customer discount,
equal-price batches, insufficient stock, invalid quantity/confirmed price,
missing reason/supplier prices, rollback and preservation of funds.
Retained-assignment cancellation and repeated shipment completion after an edit
are also verified.

<a id="inline-order-item-forms"></a>

### Inline order-item forms — 2026-11-23

Managers/admins can reduce quantity and remove a line directly in its card on
the staff order page. Forms are initially collapsed; an action opens its form
below the selected line and `Cancel` closes it without submission.
On error, the order page retains the expanded form, entered values and explanation.
Successful POSTs return to the order while preserving the source list's filters/page.

`Reduce quantity...` has a minimum quantity of 1. `Remove item...` is a separate
confirmation with a required reason. Removal depends on the number of order lines:
either of two single-unit lines can be removed, but the last line cannot.
Server-side PROCESSING, recorded-shipment and issued-invoice restrictions remain.

With an issued Invoice, the buttons remain visible subject to the quantity
and line-count restrictions. Clicking `Reduce quantity...` or `Remove item...`
expands this message below the selected line:
`Cancel the issued invoice before changing order items.`
After explicit invoice cancellation, the buttons open their editing forms.
The notice sends no POST and does not cancel the invoice automatically.
Action visibility is separate from editing permission; the server still rejects
item changes while an issued invoice exists.

Cards use `orders/manage/order_item_card.html`. Shared
`get_manager_order_detail_context()` prepares the page and binds an error form
only to the selected card; fields in different lines have distinct HTML IDs.
Direct GETs of the former edit/removal addresses redirect to the order.
The standalone `item_quantity_form.html` and `item_removal_form.html` templates
are removed. Migration `0023_add_order_item_change` is applied to the website
database in `web`; successful edits and history recording were verified manually.

The user confirmed **53 related tests in 81.790 seconds on 2026-11-23**:
11 quantity-form, six removal and 36 staff order-page tests.
`ruff check shop_epower/orders` and `git diff --check` passed
(LF/CRLF warnings only). Expansion/cancellation, errors, the last-line guard
and issued-invoice notices were also verified manually. Editing forms become
available after invoice cancellation. This is a scoped run.

<a id="inline-order-payment-forms"></a>

### Inline order payment forms — 2026-11-23

The Payment actions buttons `Register receipt...` and `Assign funds...`
expand their forms below the action row on the staff order page.
Both forms are initially collapsed; `Cancel` closes a form without submission.

Field errors and service refusals render the order page again with the submitted
form expanded and the other form collapsed. Amount, receipt method, comment
and `operation_key` remain in the relevant bound form. The forms have distinct
operation keys and HTML field IDs. Successful submissions return to the order
while preserving the source list's filters and page.

A confirmed receipt increases the customer's freely available funds.
Assigning money to an order remains a separate action; receipt registration
does not automatically settle debt. The `orders/manage/payment_actions.html`
partial and shared `get_manager_order_detail_context()` prepare the initial
page and its error responses.

The user confirmed **79 related tests in 88.412 seconds on 2026-11-23**:
11 quantity-form, five removal, 36 staff order-page, 11 receipt and 16 assignment tests.
`ruff check shop_epower/orders shop_epower/payments` and `git diff --check`
passed, with LF/CRLF warnings only. This run includes the reduction/removal
routes restored after manual testing exposed NoReverseMatch.
This is a scoped run; the latest full-project result at that checkpoint was
1107 tests on 2026-11-17.

<a id="shipment-confirmation-ui"></a>

### Full-shipment confirmation on the order page — 2026-11-23

`Complete order` opens confirmation immediately below the Order actions header.
The `orders/manage/shipment_confirmation.html` partial uses `<dialog>` and
`showModal()`: other page elements are temporarily inactive and background
scrolling is locked. Initial focus is on `Cancel`. Browser controls, including
tab search, remain available.

Opening confirmation sends no request. `Cancel` and Esc only close it, restore
page interaction and leave the order in PROCESSING. `Confirm full shipment`
sends the existing completion POST with CSRF, `status=completed` and the
preserved `next`. Full-shipment recording, debt and prepayment application
rules remain in place. The warning that shipment cannot be cancelled and
order lines cannot be edited remains visible.

The user confirmed **36 staff order-page tests in 77.028 seconds on
2026-11-23**, Ruff for `test_manager_views.py` and `git diff --check`
(LF/CRLF warnings only). Tests cover markup and server actions; positioning,
page blocking, Cancel and Esc were checked manually. The user explicitly
confirmed that Esc leaves the order in PROCESSING. This is a scoped check
after the preceding 79-test related-module run.

<a id="inline-account-money-forms"></a>

### Customer account money forms — 2026-11-24

`Register receipt...` and `Return funds...` expand their forms below Payment
actions on the account page. `Cancel` closes a form without submission.
The forms have distinct operation keys and HTML IDs. Field errors or service
refusals render the same account page: the submitted form stays expanded with
its amount, method, comment and key, while the other form is collapsed.

Receipt registration increases available funds without automatic assignment.
Payout uses the existing service: available funds only after debt is settled,
partial amounts and a selected manual method, with LIFO sources. Successful
submission returns to the account with updated balances and its search context.

`Cancel receipt...` opens Payments with account/PAID/manual filters.
`Back to account`, applying/resetting filters and pagination retain the source
account URL. Account history links use the account address, including on
error responses to a POST.

The user confirmed **62 related tests in 86.084 seconds on 2026-11-24**:
account summary, finance views, receipt entry and payouts.
`ruff check shop_epower/finance shop_epower/payments` and `git diff --check`
passed (LF/CRLF warnings only). Form display, Cancel and return links were
checked manually; debt refusal and successful inline payouts are covered by tests.

The earlier shared checkpoint passed **1182 tests in 1062.406 seconds on
2026-11-24**, together with project-wide Ruff and model/migration/whitespace checks.
It covered order-editing services, OrderItemChange, migration 0023, inline forms
and money workflows. The subsequent batch-addition checkpoint is recorded below.

<a id="batch-order-item-addition"></a>

### Batch order-item addition — 2026-11-24

Managers and administrators can add several products from the inline Order items
panel. Search by name, manufacturer article or brand shows own/supplier stock and
lead time. Selection previews the current price for the order's customer.
`calculate_product_base_price()` calculates without saving the product;
the existing update method uses the same calculation.

`Add to list` stages a quantity and confirmed price in the form. Search, selection,
pagination and removal retain the staged rows and shared reason through one POST
form. Excluded rows retain only their hidden DELETE flag. An empty draft disables saving.
No order lines, stock
reservations or history are saved during selection; the draft has no database model.
The reason is optional while preparing the list and required on `Add items`.
Whitespace-only reasons are rejected. Enter the reason once for the whole batch.

`add_order_items()` saves the batch in one transaction through `add_order_item()`.
Each new line retains its price snapshot, reservations and separate history entry
with the same reason and actor. Earlier lines remain unchanged; repeated products also create separate lines,
even at the same price. A failed item
rolls back the whole batch; error responses retain rows and the reason.
Excluded rows are not saved. No payment, invoice or financial entry is created.
PROCESSING, shipment and issued-invoice guards remain; the Add button stays visible
with an issued invoice and explains that cancellation is required first.
Customers receive 403 for all staff addition actions.

The user confirmed search, selection, stock display, staging, shared-reason
retention, removal and final saving manually. The related run passed **111 tests
in 153.416 seconds**; the full run passed **1200 tests in 1262.037 seconds on
2026-11-24**. Project-wide Ruff, model/migration consistency (No changes detected)
and `git diff --check` passed. No new migration is required for this checkpoint.

<a id="order-item-change-history"></a>

### Staff order-item change history — 2026-11-25

A separate collapsed Order item changes panel below Order items has a Change
history button on the right. It shows change type, time, the author's username,
product-name and price snapshots, before/after quantities and order totals,
and the private reason. It uses saved OrderItemChange data, including removed lines.

The selector returns only the selected order's history, newest time/pk first,
and loads authors in one query. Pages contain 20 entries; navigation expands
the panel, scrolls back to it and retains the source list's filters/page.
Links use the order-detail route and the validated back_url.

Managers and administrators can view the history; authors remain the employees
who made each edit. Customers receive 403 on the staff page, and their own
order detail exposes neither internal history nor reasons. The user confirmed
selector/view checks, seven related modules, orders Ruff, git diff --check
and manual display/collapse checks. A subsequent full run passed 1242 tests
in 1057.890 seconds on 2026-11-26. Models, links and migrations are unchanged.
All three item-editing APIs are complete; PHASE 23 closure tasks remain.

<a id="customer-order-change-indicator"></a>

### Customer order-change indicator — 2026-11-25

On the website, My Orders shows a blue Order updated badge beside the status
when saved item-change history exists. Customer order detail shows the notice
before Order information; items and totals reflect the current order.
Unchanged orders have no notice, including when another order has changes.

Detail uses order.item_changes.exists(); the list annotates has_item_changes
with Exists/OuterRef in its order query. Reading flags on loaded rows does not
issue individual history queries. Multiple changes retain one list row per order
and correct pagination.

Customers see only their own orders; another customer's detail returns 404.
Reasons and internal change history remain staff-only.
Status filters, page and My Orders → detail → Back navigation are retained.
The flag reports an edit without adding website customer approval.

The user confirmed seven targeted indicator tests and a combined run of
**36 tests in 34.759 seconds on 2026-11-25**: indicator, customer pagination/detail,
history selector and staff history views. Orders Ruff and git diff --check passed;
the list badge and detail notice were checked manually.
A subsequent full run passed 1242 tests in 1057.890 seconds on 2026-11-26.
Models, migrations and relationship diagrams are unchanged. The quantity-reduction and removal APIs follow below.

<a id="order-item-quantity-api"></a>
<a id="order-item-removal-api"></a>

### Quantity-reduction and item-removal APIs — 2026-11-25

Both operations allow managers and administrators and return an updated order
through OrderDetailSerializer with 200. Customers receive 403 even for their own order.

- `POST /api/orders/manage/items/{item_id}/reduce/` requires new_quantity and
  reason and calls reduce_order_item_quantity. Quantity must be an integer in
  1..current-1. Reducing 7 → 5 at a price of 100 releases two reserved units,
  changes 700 → 500 and records the author/reason.
- `POST /api/orders/manage/items/{item_id}/remove/` requires reason and calls
  remove_order_item. The last order line cannot be removed regardless of its
  unit count. Removing the first batch from 7 × 100 + 2 × 130 leaves 260 and
  returns seven units to stock. History retains the removed line's numeric ID
  snapshot, author, reason, quantities and order totals.

Missing/blank reasons, non-PROCESSING status, an issued invoice and a recorded
shipment are rejected with 400 without changes. A recorded shipment blocks edits
even with a PROCESSING label; its snapshots, debt and original transaction remain.
The order is reloaded before serializing its updated total and items.

Tests share api.orders.tests.test_order_item_editing_api,
TestsManagerOrderItemEditingAPI, with common setUp, a second price-batch helper
and unchanged-state checks accepting expected status/total.
**16 targeted tests** passed: eight quantity reductions and eight removals.
The first quantity-API checkpoint included 88 related tests. At the 2026-11-25
stopping point, the user confirmed **96 related tests** (api.orders and
test_order_item_editing_services), api/orders and orders Ruff, and git diff --check.
No duration was reported for the 96-test run. The subsequent full run passed
1242 tests in 1057.890 seconds on 2026-11-26. Models/migrations/links are unchanged.
Batch-addition API is also implemented in the following section.

<a id="order-item-batch-addition-api"></a>

### Batch-addition API — 2026-11-26

`POST /api/orders/manage/{order_id}/items/add/` requires one shared reason and a
nonempty items list. Each row contains an active product ID, positive integer
quantity and positive decimal confirmed_unit_price. The serializer prepares
product objects and Decimal values; the view calls the existing add_order_items
once for the complete batch and returns an updated order with 200.

Managers and administrators may perform the action; customers receive 403 even
for their own order. Each new line has its own ADDED entry with the shared
reason and actual author. Existing price batches are retained.
The baseline example is 700 + 2 × 130 + 1 × 260 = 1220.
Prices use the order owner's category: a customer discount of 10% and manager
category of 20% require confirmed prices 117/234, producing a total of 1168.

Invalid nested data rejects the request before saving. Insufficient stock in the
second row or a stale confirmed price rolls back the whole batch, including the
first processed line, reservations and history. A supplier price changed before
the request remains. The service enforces PROCESSING, issued-invoice and recorded-
shipment guards. Adding items creates no receipt, invoice or financial transaction.

The shared module now has **29 targeted API tests**: 8 reductions, 8 removals and
13 additions. **109 related tests in 89.852 seconds** passed on 2026-11-26.
The full run passed **1242 tests in 1057.890 seconds**; project-wide Ruff,
makemigrations --check --dry-run (No changes detected) and whitespace checks passed.
Models, migrations and relationships did not change; diagrams remain current.
History and the item-editing APIs are committed as `6da4d12`.

<a id="account-customer-orders-navigation"></a>

### Customer account to customer orders — 2026-12-01

Customer orders in Customer information opens the staff list of all orders
belonging to the account owner. The customer_id filter uses the exact user ID;
status=all includes completed and cancelled orders. Access remains restricted
to managers and administrators.

Back to account appears to the right of the list heading and returns to the
source account with its account-search parameters. The existing helper validates
next. Apply retains the customer and return URL through hidden fields and starts
on page one. Reset restores All for that customer and retains the return URL;
the general list keeps its existing active-order default. Pagination by 20 and
Open → Back retain the customer, status, page and path back to the account.

Invoices waiting counts only that customer's NEW/PROCESSING orders needing an
invoice without an active ISSUED document. The selected list status does not
change this count. The list and counter share get_customer_queryset.

Checks on 2026-12-01: **52 related tests in 80.826 seconds** — 5 new list tests,
36 existing manager-view tests and 11 account-detail tests, including the new
navigation test. Ruff for finance/orders, git diff --check and manual checks passed.
Models, migrations, financial operations and relationship diagrams are unchanged.
At this checkpoint, the latest full run was **1242 tests on 2026-11-26**.

<a id="order-funds-models"></a>

## Order Funds and Shipment Models

Status as of 2026-11-11. The model links and settlement services below are
implemented. Staff receipt registration and assignment/cancellation are connected
to the website and API; customer balances are available on the profile and API.
Independent concurrency checks remain open.

### Receipts and assignment — implemented

Arrows point from the model holding a reference to the referenced model.
They are database links, not automatic money movements.

```mermaid
flowchart TB
    P["Payment<br/>Confirmed receipt workflow"]
    O["Order<br/>Customer order"]
    A["OrderFundAssignment<br/>Amount assigned to an order"]
    S["OrderFundAssignmentSource<br/>Deposit portion funding an assignment"]
    T["AccountTransaction<br/>Financial ledger entry"]
    C["CustomerAccount<br/>Available funds and debt"]

    P -->|"order · optional"| O
    P -->|"deposit_transaction · 1:1, optional"| T
    A -->|"order"| O
    A -->|"account_transaction · 1:1"| T
    S -->|"assignment"| A
    S -->|"deposit_transaction"| T
    O -->|"customer_account"| C
    T -->|"account"| C
```

- `Payment` records a confirmed receipt in the new manual receipt workflow.
  Its deposit link is optional in the schema for legacy records; legacy
  pending payments are not proof that money was received.
- `Payment.order` is now optional. The database constraint
  `payment_requires_order_or_deposit` requires at least one populated reference:
  `order` or `deposit_transaction`; both are allowed.
  An orderless receipt identifies its account through `deposit_transaction.account`.
  `record_manual_account_payment` is implemented; its module passes 18 tests,
  including rejection of Invoice creation without an order.
  Pages and receipt read/registration APIs support orderless receipts.
  Staff account detail now shows the three balances and Register receipt.
  Account/search return context is retained; transactions start collapsed and
  remain expanded when paging through their existing 20-entry history.
- `OrderFundAssignment` records which amount was explicitly assigned to an
  order. `Payment.order` alone does not assign money or settle that order.
- `OrderFundAssignmentSource` records the deposit portions used. For deposits
  of 40 and 60, an assignment of 70 has two FIFO source rows: 40 and 30.
  Available funds become 30; debt remains zero before shipment.
- `AccountTransaction` is the ledger; `CustomerAccount` stores its current
  available/debt projections. Reversals append history rather than deleting
  assignments or their source records.

### Shipment and application — full-shipment workflow implemented

`OrderShipment`, `OrderShipmentItem` and `OrderFundApplication` exist.
The diagrams show implemented model links. Full-shipment orchestration is
connected to the existing website and API completion actions as of 2026-10-20.

```mermaid
flowchart TB
    F["OrderFundApplication<br/>Application of assigned funds"]
    A["OrderFundAssignment<br/>Assigned funds"]
    H["OrderShipment<br/>Shipment and full obligation"]
    T["AccountTransaction<br/>Financial ledger entry"]
    C["CustomerAccount<br/>Customer financial account"]
    O["Order<br/>Customer order"]
    I["OrderShipmentItem<br/>Shipped item snapshots"]
    OI["OrderItem<br/>Original order line"]

    F -->|"assignment"| A
    F -->|"shipment"| H
    F -->|"account_transaction · 1:1"| T
    H -->|"order"| O
    H -->|"customer_account"| C
    H -->|"debt_transaction · 1:1"| T
    I -->|"shipment"| H
    I -->|"order_item"| OI
    OI -->|"order"| O

```

`OrderShipment` retains the order, account, obligation transaction, full amount,
currency, actor and time. Currently a database constraint permits only one
shipment per order; the underlying foreign key leaves room for future partial
shipments. One debt transaction cannot be reused for multiple shipments.

`OrderShipmentItem` retains the original order-line link and independent name,
unit-price, quantity, total and currency snapshots. Quantity must be positive;
an order line cannot repeat within one shipment. Independent snapshot storage
is implemented, and the shipment service automatically copies the order lines.
It validates a non-empty order and the saved total against items and shop-paid
delivery. Snapshot storage alone does not prevent direct historical edits;
broader edit protection and independent concurrent-workflow coverage remain open.

`OrderFundApplication` stores `assignment`, `shipment`, `account_transaction`,
`amount` and `created_at`. Its three model tests and scoped Ruff checks pass;
amount must be positive and the financial entry cannot be reused.
Assignment and shipment use
foreign keys for future partial shipments; the financial entry is one-to-one.
The service must validate matching order, account and currency, active
assignment capacity and the shipment's outstanding obligation.

### Implemented full-shipment settlement example

For a 100 order, a receipt of 100 and an explicit assignment of 60:

| Action | AccountTransaction type | Available | Debt |
|---|---|---:|---:|
| Confirm receipt | `DEPOSIT` | 100 | 0 |
| Assign 60 to the order | `FUNDS_ASSIGNMENT` | 40 | 0 |
| Record full shipment of 100 | `DEBT_INCREASE` | 40 | 100 |
| Apply the assigned 60 | `FUNDS_APPLICATION` | 40 | 40 |

These are four entry types of the same `AccountTransaction` model.
The shipment obligation uses the saved `Order.total_price`: delivery paid to
the shop is included; delivery paid separately to the carrier is excluded.
The last two steps must commit atomically, so the intermediate debt of 100
is not exposed as a committed state. Already assigned money is not deducted
from available funds again. Existing `allocate_customer_funds()` decreases
both balances and is unsuitable for this application step.

`record_customer_funds_application()` is implemented: available delta is zero,
debt delta is minus the positive amount. The order/shipment service must prove
the matching assignment; the low-level finance function alone does not.
`Complete order` now uses `complete_order_shipment()`: the shipment, item
snapshots, full obligation, application of active pre-shipment assignments and
`COMPLETED` status commit atomically. A permitted retry returns the existing
shipment without repeating money movements. Cancelled assignments are excluded;
shipment-level limits prevent using unrelated account debt as capacity.
Post-shipment assignment/removal services are implemented as of 2026-10-22.
For a shipped order of 100 with available funds of 100 and debt of 100,
assigning 60 records `FUNDS_ASSIGNMENT` and `FUNDS_APPLICATION` atomically:
available funds become 40 and debt becomes 40. Whole-assignment removal adds
two `REVERSAL` entries, restoring available funds and debt to 100. The receipt,
shipment and original assignment/application records remain; the order stays
`COMPLETED`. Same-key retries do not repeat balance changes. Dedicated staff
receipt registration and assignment/cancellation are connected to the website
and API. Independent concurrency tests remain pending.

### Full-shipment confirmation — agreed scope

The website completion form now requests explicit browser confirmation: "Confirm full shipment of order #...? Once confirmed, shipment
cannot be cancelled and order items cannot be edited on the website."
Cancelling the dialog sends no completion request and changes nothing.

PHASE 23 does not implement correction/reopening of a confirmed shipment:
no correction action, shipment-reversal service, corrected-shipment state or
replacement-shipment flow. Keep the existing one-shipment-per-order constraint,
not a conditional "one active shipment" constraint. A real goods return remains
a separate deferred workflow. An accidentally confirmed shipment cannot be
corrected through the standard website workflow in this scope.

The dialog reduces accidental clicks, not deliberate abuse. Server-side
authorization, status/consistency checks, locking, atomicity and idempotent retry
remain mandatory. Assignment removal, receipt correction and actual cash/bank
refunds remain separate agreed money workflows; they do not reopen shipment.

See the [PHASE 23 plan](phase-23-deposits-and-order-settlement.md#order-funds-models)
for implementation boundaries and remaining work.

---

## 🏗️ Architecture

Shop_ePower uses modular Django applications. Each application owns a specific business responsibility, while services and selectors keep business rules separate from presentation and transport layers.

### Application Responsibilities

| Application | Responsibility |
|---|---|
| `accounts` | Users, roles, authentication, customer profiles and legal entities |
| `catalog` | Products, categories, brands, images, variants and public catalog |
| `suppliers` | Suppliers, supplier products, warehouse and external inventory |
| `cart` | Shopping cart, cart items and price snapshots |
| `orders` | Checkout, orders, stock reservation, delivery, fund-assignment sources and release on cancellation |
| `payments` | Confirmed receipt services, legacy payment transitions, invoice lifecycle, history and PDF generation |
| `finance` | Personal and legal financial accounts, transaction ledger, atomic balance services, status history and staff finance views |
| `notifications` | Email services and asynchronous notification tasks |
| `chat` | Rooms, messages, attachments, assignment and unread state |
| `api` | REST API endpoints, serializers and permissions |
| `core` | Shared currency, pricing, settings, utilities and infrastructure |

### Application Architecture

```mermaid
flowchart TD
    Customer([Customer])
    Manager([Manager / Admin])

    Accounts[accounts]
    Catalog[catalog]
    Suppliers[suppliers]
    Cart[cart]
    Orders[orders]
    Payments[payments]
    Finance[finance]
    Notifications[notifications]
    Chat[chat]
    API[api]
    Core[core]

    Customer --> Accounts
    Customer --> Catalog
    Customer --> Cart
    Customer --> Orders
    Customer --> Payments
    Customer --> Chat

    Manager --> Orders
    Manager --> Payments
    Manager --> Finance
    Manager --> Chat
    Manager --> Suppliers

    Accounts --> Cart
    Accounts --> Orders
    Accounts --> Finance
    Catalog --> Cart
    Catalog --> Orders
    Suppliers --> Orders
    Cart --> Orders
    Orders --> Payments
    Orders --> Finance
    Orders --> Notifications
    Orders --> Chat
    Payments --> Notifications
    Payments --> Finance

    Accounts --> API
    Catalog --> API
    Suppliers --> API
    Orders --> API
    Payments --> API

    Core -. shared services .-> Accounts
    Core -. shared services .-> Catalog
    Core -. shared services .-> Suppliers
    Core -. shared services .-> Orders
    Core -. shared services .-> Payments
    Core -. shared services .-> Finance
```

### Infrastructure Architecture

```mermaid
flowchart LR
    Browser[Browser] --> Web[Django Web :8000]

    Web --> PostgreSQL[(PostgreSQL)]
    Web --> Redis[(Redis)]
    Web --> Worker[Celery Worker]

    Beat[Celery Beat] --> Redis
    Redis --> Worker

    Worker --> PostgreSQL
    Worker --> Email[Email Backend]

    Flower[Flower :5555] --> Redis
    Flower --> Worker
```

### Design Principles

- Clear separation of business domains
- Thin views and API views
- Service-layer commands for business operations
- Selectors for optimized read operations
- Snapshot data for historical integrity
- Explicit permissions for client, manager and administrator roles
- Celery tasks as thin orchestration functions
- Primitive identifiers passed through task queues
- `transaction.on_commit()` for post-transaction tasks
- Regression tests for every discovered production-like issue
- Technical debt documented instead of hidden

---

## 🧭 Design Principles

The project follows a small set of engineering principles.

- **Business First** — business requirements drive architecture.
- **Evolution over Revolution ⭐** — existing, working components are evolved instead of rewritten. New functionality extends the current architecture while preserving stability whenever practical.
- **Test Driven Development** — new functionality is protected by automated tests.
- **Clean Architecture** — business logic belongs in services and domain layers.
- **Domain Separation** — each application owns a single business responsibility.
- **Documentation First** — documentation evolves together with the code.
- **CI Before Merge** — important changes should pass automated validation.
- **One Logical Sprint = One Commit** — each completed sprint ends with a meaningful Git commit.

---

## ⚙️ Technology Stack

| Layer | Technologies |
|---|---|
| Language | Python 3.14 |
| Web Framework | Django 6.0.5 |
| Dependency Management | Poetry and poetry.lock |
| REST API | Django REST Framework, Simple JWT |
| API Documentation | drf-spectacular, Swagger / OpenAPI |
| Database | PostgreSQL |
| Cache & Broker | Redis |
| Background Tasks | Celery |
| Scheduler | django-celery-beat |
| Monitoring | Flower |
| PDF Generation | ReportLab |
| Frontend | Django Templates, Bootstrap, JavaScript |
| Infrastructure | Docker, Docker Compose |
| Testing | Django TestCase, DRF API tests, regression tests |
| Code Quality | Ruff |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Container Registry | GitHub Container Registry (GHCR) |

---

## 🚀 Quick Start with Docker

### 1. Clone the Repository

```bash
git clone https://github.com/asmpc/Shop_ePower.git
cd Shop_ePower
```

### 2. Create the Environment File

Linux / macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Update the values in `.env` before starting the project.

### 3. Build the Image and Start PostgreSQL / Redis

```bash
docker compose build
docker compose up -d --wait postgres redis
```

### 4. Apply Database Migrations

```bash
docker compose run --rm --no-deps web python manage.py migrate
```

### 5. Start the Full Stack

```bash
docker compose up -d --wait
```

Applying migrations before starting all application services allows the
web health check to succeed on a fresh database.

### 6. Create a Django Administrator

```bash
docker compose exec web python manage.py createsuperuser
```

Application roles (`CLIENT`, `MANAGER`, `ADMIN`) are separate from Django's
staff and superuser flags. Assign the appropriate application role through
the user form in Django admin to access staff pages on the website.
Customer registration and legal-profile services create financial accounts;
manually created demonstration users may require explicit account setup
before checkout.

### 7. Open the Application

| Service | Address |
|---|---|
| Shop | <http://127.0.0.1:8000/shop/> |
| Django Admin | <http://127.0.0.1:8000/admin/> |
| Swagger / OpenAPI | <http://127.0.0.1:8000/api/schema/swagger-ui/> |
| Flower | <http://127.0.0.1:5555> |

---

## 🐳 Docker Compose Services

| Service | Purpose | Host Port |
|---|---|---:|
| `web` | Django development web server | `8000` |
| `postgres` | PostgreSQL database | `5433` |
| `redis` | Celery broker and result backend | `6380` |
| `celery_worker` | Background task execution | — |
| `celery_beat` | Database-backed periodic task scheduler | — |
| `flower` | Celery monitoring dashboard | `5555` |

The application services use one shared Docker image with different startup commands.

Persistent Docker volumes preserve:

- PostgreSQL data;
- Redis data.

The development bind mount:

```yaml
./src:/app/src
```

allows source-code and template changes to appear inside the running container without rebuilding the image.

---

## 🔧 Useful Commands

### Environment

```bash
docker compose up -d
docker compose ps
docker compose restart
docker compose down
```

### Logs

```bash
docker compose logs -f web
docker compose logs -f celery_worker
docker compose logs -f celery_beat
docker compose logs -f flower
```

### Django

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py shell
```

### Tests

```bash
docker compose exec web python manage.py test
```

Run a specific test module:

```bash
docker compose exec web python manage.py test shop_epower.catalog.tests.test_product_list_inventory
```

### Celery

```bash
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec celery_worker celery -A config inspect active
```

### Local Poetry Environment

Run these commands from the repository root after configuring `.env` and
making PostgreSQL and Redis available to the local application:

```bash
poetry install --no-root
poetry run python src/manage.py check
poetry run python src/manage.py makemigrations --check --dry-run
poetry run ruff check src
poetry run python src/manage.py test
```

When working inside `src`, use `manage.py` instead of `src/manage.py`.
The application Docker image installs runtime dependencies; local Poetry
and the CI quality job also install the development tools.

More commands and troubleshooting instructions are available in [`docs/docker.md`](docker.md).

---

## 🌐 REST API

The project exposes client, manager and administrator workflows through Django REST Framework.

### Main API Areas

- authentication and JWT tokens;
- product catalog;
- suppliers and supplier products;
- client checkout and orders;
- manager order processing;
- client payments;
- manager payment actions;
- payment history;
- invoice details;
- PDF invoice downloads;
- invoice creation by order ID, and client document/PDF access by invoice ID;
- invoice cancellation by managers and administrators with a required reason.

### Customer balances

`GET /api/accounts/balances/` requires authentication and returns the user's
own accounts with type, status, currency, available funds, assigned prepayment
and debt. Monetary values are two-decimal strings; missing accounts return an
empty list without creating an account. Unauthenticated requests receive 401;
POST/PUT/PATCH/DELETE receive 405. A `user_id` parameter cannot change ownership.

### Staff money actions

Managers and administrators can perform these actions; customer POSTs are forbidden.

| Action | POST endpoint | Result |
|---|---|---|
| Confirm receipt | `/api/payments/manage/orders/{order_id}/receipts/` | A PAID Payment and an available-balance credit |
| Assign order funds | `/api/orders/manage/{order_id}/funds/assign/` | An assignment; after shipment, settlement of its corresponding debt |
| Cancel assignment | `/api/orders/manage/fund-assignments/{assignment_id}/cancel/` | Reversal entries; the receipt and shipment are retained |

Receipts require `amount`, `method` and `operation_key`, with optional `comment`.
Manual methods are `on_receipt` (office) and `invoice` (bank transfer);
this action cannot confirm online payments. An Invoice is neither required
nor created automatically. Assignment takes `amount`, `operation_key` and
optional `comment`; cancellation takes `operation_key` and a required non-blank
`comment`. Cancellation applies to the whole selected assignment, without an amount field.

The caller supplies the key. Same-key retries do not repeat money movements;
changed data under an existing key is rejected. A new-key second cancellation
is also rejected. Successful receipt/assignment returns 201, including safe
retries; cancellation returns 200 with `assignment_id` and `reversal_id`.
Invalid data/business-rule failures return 400; authenticated customer POSTs
return 403.

Swagger / OpenAPI documentation is available at
[`/api/schema/swagger-ui/`](http://127.0.0.1:8000/api/schema/swagger-ui/),
with the schema at [`/api/schema/`](http://127.0.0.1:8000/api/schema/).

---

## 🧪 Testing

Shop_ePower is developed with a strong automated-testing focus.

**1235 tests passed on 2026-12-11 in 1093.464 seconds.**
Project-wide Ruff, `makemigrations --check --dry-run` (No changes detected)
and `git diff --check` passed; only LF/CRLF warnings remain.

The full suite covers RU/ENG behavior and PHASE 23 financial workflows.

Test refactor on 2026-12-11: small helpers prepare shared order items and
receipt histories; local methods group repeated unchanged-state assertions.
Stable database fixtures use `setUpTestData()` in 35 classes instead of 7;
authentication, request clients and mocks remain per test. HTML text checks
share a normalization helper, and CSRF tokens are read from the intended
form by its attributes. Fully mocked task wrappers use `SimpleTestCase`.
After the UI updates there were 1242 test methods; there are now 1235:
identical role checks and
validation variants now use labelled `subTest` cases. LIFO, retries,
rollback, concurrency and financial effects before/after shipment remain
separate checks. The eight-test selector pilot passed in 0.409 seconds
after the refactor versus 3.164 seconds before it; this measures that
module rather than the whole project.

The PHASE 23 checkpoint covered eight concurrency tests, the invoice
issuance race fix and two order → financial account → order navigation tests.
Obsolete tests were removed with the retired payment workflows.

The manual money scenario is confirmed; current-database reconciliation before
and after it reported **Issues: 0**. Models and migrations are consistent.
Dated intermediate results remain in the
[PHASE 23 plan](phase-23-deposits-and-order-settlement.md#phase-23-final-checkpoint).

Tests run against an isolated PostgreSQL test database. GitHub Actions is
configured to execute the full suite on pushes to `dev` and `main`, and on
pull requests targeting `main`.

On 2026-11-10 the user confirmed **14 payment/history model tests** in
11.231 seconds, scoped Ruff and `makemigrations --check --dry-run`.
They cover a linked orderless receipt, rejection when both references are absent,
and compatibility with existing order-linked payments. Model migrations exist;
the user confirmed the website database migration check on 2026-11-11.
A subsequent run passed **86 related tests** in **138.452 seconds**, covering
receipt/correction services, the summary, order/unpaid-list views and invoices.
Ruff for orders/payments passed; git diff --check reported only LF/CRLF warnings.
`record_manual_account_payment` is implemented: office/bank funds without an order,
one PAID Payment and one credit, with no automatic assignment or debt.
The user confirmed 17 new-module tests and scoped Ruff; related receipt/correction
modules also passed during refactoring. Shared validation and Payment creation use
internal helpers.
Payment pages and email search support orderless receipts.
The client API identifies ownership through the account and returns
`customer_account_id`; the staff API also returns the customer email.
`POST /api/payments/manage/accounts/{account_id}/receipts/` is implemented:
staff permissions, office/bank funds, key retries/conflicts and
400/401/403/404 responses without extra credits. Input precision now matches
Payment: 12 total digits and 2 decimal places. The user confirmed related API
modules, Ruff and git diff --check. Both follow-ups are complete: legacy Invoice
validators reject receipts without orders, and the separate client-own-history
read test is restored. The user confirmed the 18-test receipt-service module,
7-test client module, related Invoice modules and Ruff.
As of 2026-11-11, staff account detail and the orderless receipt form are implemented.
The summary reuses the available-funds, assigned-prepayment and debt computation.
Form Back, successful POST and return to account search retain their parameters;
external return URLs are rejected. Repeating a form does not double-credit funds,
customers receive 403 on GET/POST, and form precision matches Payment (12, 2).
Transactions start collapsed, contain 20-entry pagination and stay expanded on
page changes. The user confirmed 8 form tests, 7 account-detail tests, related
checks and Ruff, plus manual summary, search-return and history-toggle checks.
The user then confirmed the full run of **1002 tests in 1215.051 seconds on
2026-11-11**, project-wide Ruff and git diff --check (LF/CRLF warnings only).

Order financial UI follow-up (2026-11-11): all three histories retain expansion
on their own page changes. Open payment and Back preserve the order history
pages and original list filters; unrelated orders and external returns are rejected.
Duplicate assignment-test preparation was removed. Summary boundaries cover other
orders on the same account, another order's debt, cancelled assignments, full
settlement and prepayment before shipment. The user confirmed **99 related tests
in 123.751 seconds**, **6 summary-selector tests**, Ruff and git diff --check.
Steps 5 and 6 are implemented: order financial UI and service/website/API
receipt correction. The full run on 2026-11-12 passed 1047 tests;
next review the staged diff and create the checkpoint commit.

As of 2026-11-11, cancellation validates payment/deposit amount, currency and order
account consistency. Orderless and post-shipment cases, explicit assignment release
and preservation of COMPLETED/debt are covered. The website form requires a reason
and operation key, preserves return context, displays service errors and enforces
staff permissions and retry safety. Legacy payments without deposits have no action
and return 404 on the form. Account now has Cancel receipt... → Payments filtered
by account_id/paid/manual; personal/legal accounts stay separate and invalid IDs
return no results. The user confirmed 56 related tests in 59.639 seconds and
**29 final checks in 38.584 seconds: 18 service and 11 website tests**.
Ruff and git diff --check passed (LF/CRLF warnings only). The API was not connected
at that checkpoint.

As of 2026-11-12, `POST /api/payments/manage/{payment_id}/receipts/cancel/`
(`api-payments:manager-cancel-receipt`) uses the same cancellation service.
Reason and key are required. Covered responses are 200/400/401/403/404, both staff
roles, bank receipts, retries/conflicts, assignment dependencies, missing/legacy
payments, balances and history. The user confirmed **11 API tests in 9.371 seconds**,
API Ruff and diff. Confirmed modules contain 18 service, 13 website and 11 API tests.

Following manual feedback on 2026-11-12, payment detail and order receipt history
show Registered by — the original deposit author's username
(`deposit_transaction.created_by`). Changed by separately identifies the staff
member who cancelled the receipt; registration authorship is retained. System
is shown for system operations without a user, and Unknown for missing authorship.
Authors are loaded with select_related; 20-entry history pagination is retained.
The user confirmed **49 related tests in 79.340 seconds**, Ruff and diff.
After the author-display fix, the full run passed on 2026-11-12: **1047 tests
in 938.154 seconds**, project-wide Ruff and diff (LF/CRLF warnings only).
A separate post-fix visual confirmation of the author labels has not been reported. Independent concurrency and final
reconciliation remain in step 9; actual payouts remain in step 7.


As of 2026-11-04, the user confirmed targeted customer-balance checks: 10 selector
tests, 6 profile tests and the existing frontend-auth module. Scoped Ruff,
git diff --check and a manual website check also passed.

The shipment-service module has 19 passing tests. Related order workflow,
staff-page and API modules, scoped Ruff and migration-drift checks also pass.
The user applied the new finance/order migrations to the runtime database and
manually confirmed that completing an unpaid order adds its full obligation
without changing available funds. Independent concurrency coverage for the new
shipment/assignment workflows remains open; the full suite does not prove it.
On 2026-10-25 the user reported all 13 cancellation-view tests, related assignment
view/selector and manager-order-view modules, and Ruff passing. Assignment,
cancellation and retained order-list filters were also checked manually.
After these checks, the user also ran the full project suite: all 846 tests passed.

The test suite covers:

- Django models;
- selectors;
- service-layer business rules;
- frontend views;
- checkout and profile workflows;
- stock reservation and rollback;
- payment transitions;
- financial account lifecycle, ledger entries and balance projections;
- idempotency, allocation limits, reversals, rollback and concurrent operations;
- permissions;
- invoice lifecycle;
- PDF responses;
- REST API endpoints;
- asynchronous notification integration;
- regression scenarios found during manual testing.

Examples of protected regressions include:

- profile completion before checkout;
- secure redirect through the `next` parameter;
- inventory quantity and supplier lead time in catalog cards;
- payment state-transition validation;
- administrator-only legacy reset and protection of financially credited receipts;
- checkout without an automatic payment, actual receipt registration and idempotent account credits;
- order-based invoice issuance without payment, cancellation and reissue;
- client invoice/PDF ownership checks and paginated staff invoice history;
- order-to-account linking and rejection of checkout without the matching account;
- FIFO funding portions, active-use limits and idempotent pre-shipment assignment;
- whole-assignment release, retained history and reuse of released funds;
- automatic release on authorized staff/customer order cancellation and rollback on failure;
- list pagination, preserved filters and safe return navigation;
- unread-message visibility and closed-room behavior by role.

---

## ✅ Continuous Integration

Shop_ePower uses GitHub Actions as an automated quality gate.

```text
Push to dev / main OR pull request to main
                    │
          ┌─────────┴─────────┐
          ▼                   ▼
      Django CI          Ruff Quality
  PostgreSQL / Redis     Poetry + Ruff
  Checks + migrations
  Full test suite
          │                   │
          └─────────┬─────────┘
                    ▼
             Docker image build
                    │
                    ▼
      Image checks + container smoke test
                    │
                    ▼
       Full Docker Compose integration
                    │
                    ▼
      GHCR publishing on push events only
```

The CI workflow currently provides:

- execution on pushes to `dev` and `main`;
- execution for pull requests targeting `main`;
- Python 3.14 setup;
- Poetry installation and dependencies from the lock file;
- isolated PostgreSQL and Redis service containers;
- service health checks;
- Django configuration validation;
- real PostgreSQL and Redis connection checks;
- protection against forgotten migrations;
- execution of the full automated test suite;
- a separate Ruff quality job;
- a Docker build after the test and quality jobs succeed;
- Docker layer caching through GitHub Actions;
- Django checks and a container smoke test;
- full Compose startup with migrations, web, Flower, worker and Beat checks;
- image publishing to GHCR on pushes, with `dev`, `latest` and commit tags
  according to the branch.

The workflow is stored in:

```text
.github/workflows/ci.yml
```

Image publishing is already configured. Deployment automation remains later
work; the immediate delivery target is the controlled test pilot after
PHASE 23 settlement integration, PHASE 24 RU/ENG localization and PHASE 25 minimal 1C exchange.

---

## 📚 Documentation

Technical documentation is stored in the [`docs/`](./) directory.
The roadmap and PHASE 22/23/24 plans are published in both English and Russian;
see the [Russian documentation index](ru/README.md).

| Document | Description |
|---|---|
| [`docs/docker.md`](docker.md) | Docker commands, logs, diagnostics and daily workflow |
| [`docs/architecture.md`](architecture.md) | Current project and infrastructure architecture |
| [`docs/deployment.md`](deployment.md) | Production deployment plan |
| [`docs/github-actions.md`](github-actions.md) | Current CI workflow and future CI/CD plan |
| [`docs/roadmap.md`](roadmap.md) | Master development roadmap |
| [`docs/phase-22-customer-financial-core.md`](phase-22-customer-financial-core.md) | Financial core rules and completed PHASE 22 work |
| [`docs/phase-23-deposits-and-order-settlement.md`](phase-23-deposits-and-order-settlement.md) | Completed order funds/shipment settlement and verification history |
| [`docs/phase-24-ru-en-localization.md`](phase-24-ru-en-localization.md) | Current RU/ENG website localization plan |
| [`docs/localization-notes.md`](localization-notes.md) | Brief implementation and catalog-maintenance notes |

Documentation records both implemented behavior and planned work. The
roadmap and current phase plan identify the remaining integration tasks.

---

## 📈 Project Status

### ✅ Completed

- Catalog, pricing, suppliers and inventory
- Customer profiles, authentication and authorization roles
- Shopping cart, checkout, orders and stock reservations
- Delivery, cancellation and reservation rollback
- Payment status workflows, invoices and PDF documents
- Email notifications and customer–manager chat
- Client and staff REST APIs
- Poetry dependency management and shared test helpers
- Ruff quality checks
- Docker Compose infrastructure
- GitHub Actions checks, Docker integration tests and GHCR publishing
- PHASE 22: personal and legal financial accounts, atomic financial
  services, transaction ledger and account status history
- Read-only staff finance pages with search, filters and pagination
- Paginated order and chat lists with preserved navigation
- New orders linked to the owner's matching financial account
- Website/API checkout stores a payment preference without creating a payment
- Multiple receipts per order and an atomic manual receipt-credit service
- Pre-shipment assignment/release services with FIFO sources and retained history
- Automatic fund release during authorized customer and staff order cancellation
- Order-based invoice issuance, staff cancellation and reissue with retained history
- Payment-independent client invoice data/PDF access and paginated staff history
- Removal of active failed-payment paths; historical data preserved
- Full suite: 1235 tests in 1093.464 seconds on 2026-12-11; project-wide Ruff, migration consistency and whitespace checks passed
- Legacy mock/Pending and manual status-change/reset actions removed; history preserved
- Manual cash/bank payouts: LIFO sources, staff website form, API and combined receipt/payout journal
- Atomic full shipment, independent item snapshots and prepayment application
  connected to website/API completion; browser confirmation and staff-only POST
- Runtime finance/order migrations applied and unpaid-shipment debt checked manually
- Post-shipment assignment/removal services: assignment-service module and scoped
  Ruff passed on 2026-10-22; the subsequent full 846-test run passed on 2026-10-25
- Staff website receipt registration: office/bank funds, safe same-key retries,
  validation errors and preserved navigation; related modules and scoped Ruff pass
- Staff website assignment/cancellation and paginated history: 13 cancellation-view
  tests and related modules plus Ruff passed on 2026-10-25; manual actions and
  preserved order-list filters confirmed

### PHASE 23 Result

**Implementation and acceptance checks are complete; the result is published as `9497e98`.**

The account link, receipt-service foundation, website/API invoice block,
and pre-shipment assignment/release services are implemented. New orders
require the matching financial account; invoices do not require a payment
and do not themselves change funds or debt. Existing authorized order
cancellation now releases active assignments atomically.

Shipment and shipment-item records and the debt-only application primitive
are now implemented and scoped-tested, together with `OrderFundApplication`.
`Complete order` is connected through the existing website and API status action;
the website asks for confirmation, and unauthorized completion POSTs return 403.
Shipment correction/reopening remains out of PHASE 23 scope.

Post-shipment assignment/removal services are implemented and module-tested.
A matching recorded shipment is required; order limits, same-key retries,
rollback and reuse after cancellation are covered. Assignment removal restores
available funds and the corresponding debt, preserving `COMPLETED`, the receipt
and historical rows. The user reports the module and scoped Ruff passing on
2026-10-22; at that service checkpoint no new full-project run or manual
assignment/removal check was claimed.

Staff website receipt registration is implemented: managers/admins record actual
office/bank funds through the atomic service, without assigning them to the order.
The form preserves its operation key on errors; same-key retries and conflicting
data are tested. Order/list navigation context is retained. The user reports
receipt-view, receipt-service and manager-order-view modules plus scoped Ruff
passing. Manual website checks confirmed form opening, return navigation and
actual receipt registration: available funds increase by the received amount,
while debt remains unchanged. The subsequent full 846-test run passed on 2026-10-25.

Staff assignment/cancellation forms are implemented as of 2026-10-25. They use
the atomic services; paginated history retains the assignment, cancellation
reason and actor. Cancellation requires a non-blank reason; same-key retries
are safe and a new-key second cancellation shows an error without another credit.
Customer POST is forbidden. Links, hidden next fields and return navigation
preserve the original order-list filter/page. All 13 cancellation-view tests,
related assignment-view/selector and existing manager-order-view modules, and
Ruff passed. Manual assignment/cancellation and filter preservation were
confirmed. At that website milestone, the full suite passed 846 tests on 2026-10-25.

As of 2026-10-28, receipt registration, assignment and whole-assignment
cancellation API actions delegate to the existing atomic services. The 25 new
tests (8 receipt, 9 assignment, 8 cancellation) cover permissions, amounts,
required keys/reasons, retries, conflicting keys and retained history.
Post-shipment assignment/cancellation retain COMPLETED. The user reports related
order/payment API modules, receipt/assignment service modules, Ruff and
git diff --check passing. No models changed and no new migration is required.
The subsequent full suite passed **871 tests in 1076.950 seconds on
2026-10-28**. Project-wide Ruff passed; git diff --check reported only
LF/CRLF warnings, with no whitespace errors. Independent concurrency
verification remains open.

As of 2026-11-04, customer balances are available on the website at
`accounts:profile`. The `get_customer_account_balances()` selector loads the
user's own accounts and balance figures in one SQL query. Assigned prepayment
equals active assignments minus active shipment applications; reversed entries
are excluded and applied funds are not counted again. Personal and legal
accounts are displayed separately with their own currency, available funds,
assigned prepayment and debt. A missing account produces an empty result and
message without creating an account. The navbar username opens the profile;
Edit profile opens editing. The view uses the authenticated user, ignoring a
query-string `user_id`. The user confirmed 10 selector tests, 6 profile tests,
the existing frontend-auth module, scoped Ruff and git diff --check, plus a
manual website check. No models or migrations changed.

Customer-balance API access is implemented and verified as of 2026-11-04:
`GET /api/accounts/balances/` (`api-account-balances`) returns 200 and the
authenticated user's own accounts through the same selector as the website.
Each item contains `id`, `account_type`, `status`, `currency`,
`available_balance`, `assigned_prepayment` and `debt_balance`; monetary
values are two-decimal strings. The list is unpaginated: a user currently has
at most one personal and one legal account. Missing accounts return an empty
list without creating an account. Unauthenticated requests receive 401;
a foreign query-string `user_id` does not alter ownership. POST/PUT/PATCH/DELETE
receive 405, retaining balances and ledger history. Eight new tests cover
zero balances, authentication, ownership, prepayment, post-shipment figures,
missing accounts, separate account types and rejected writes. The user
confirmed the entire `api.accounts.tests` module, scoped Ruff and
git diff --check. Models and migrations are unchanged.

The full regression after customer balances passed on **2026-11-04:
895 tests in 787.610 seconds**. git diff --check reported no whitespace errors,
only LF/CRLF warnings.

As of 2026-11-09, the staff shipped-unpaid order list is implemented at
`/shop/orders/manage/unpaid/` (`orders:manager_unpaid_order_list`).
Managers and administrators immediately see unpaid shipments, 20 per page;
customers receive 403 and guests are redirected to login. Each row's debt is
the shipment amount minus active fund applications, excluding reversed
applications and assignments. Fully settled shipments leave the list and return
after assignment cancellation. A legacy `COMPLETED` order without an
`OrderShipment` neither creates debt nor enters the list automatically.
Email-fragment and exact order-number searches narrow the selection and combine;
invalid order numbers return no results. Pagination and order/Back links retain
filters and the page. If settlement removes the final row on a page, returning
opens the last available page with the same search.
A separate navbar `Unpaid shipments` link supports daily control. The
`Finances` dropdown contains `Payments`, `Customer accounts` and
`Transaction journal`; the duplicate journal button on the account list is removed.
The user confirmed 11 selector tests and 14 page tests, related modules,
scoped Ruff, git diff --check and a manual website check. The selector loads
the required related data in one SQL query. Models and migrations are unchanged;
the pages are read-only. The full regression after this list passed on
**2026-11-09: 920 tests in 941.617 seconds**.

Receipt correction and actual office/bank payouts are implemented.
Quantity reduction, removal and batch addition use inline order-page forms.
A batch is saved atomically with one shared reason. The 111-test related run
and the full 1200-test run passed on 2026-11-24. Batch addition is committed
as `835daed`. Staff change history and the customer indicator are implemented.
The combined customer run passed 36 tests in 34.759 seconds on 2026-11-25,
with orders Ruff, whitespace and manual display checks.
The quantity-reduction API first passed eight targeted tests and 88 related tests.
Item removal is also complete: 16 combined targeted tests and 96 related tests,
api/orders and orders Ruff, and whitespace checks passed.
History and item-editing APIs are committed as `6da4d12`; account-to-orders
navigation is committed as `f275fd1`. Pending/default/mock cleanup is implemented
and checked: PAID/CANCELLED, MANUAL only, readable archive history and migration 0019.
The agreed 8-scenario concurrency block passed on 2026-12-03; the invoice race
is fixed. Reconciliation and the manual end-to-end scenario passed with Issues: 0;
direct order/account round-trip navigation is checked. Final full regression passed:
1214 tests in 1284.832 seconds, together with all quality checks.
See the [historical PHASE 23 checkpoint](phase-23-deposits-and-order-settlement.md#item-editing-next-session).

Receipt confirmation, assigning funds to an order, shipment settlement and
real payout are separate actions. Existing debt allocation cannot substitute
for pre-shipment assignment. New invoices and PDFs already use independent
line snapshots; legacy demonstration invoice backfill is excluded.

### 🗺️ Next Milestones

Order updated by user decision on 2026-12-03.

- PHASE 24: [full RU/ENG website localization](phase-24-ru-en-localization.md), Russian by default and a persistent language choice
- PHASE 25: import in-stock products and prices from 1C; contract and connection work resume when database access is available
- PHASE 26: an internet-accessible test pilot without real sales or live payments

Further capabilities remain in the [roadmap](roadmap.md), including
partial shipments, external payment providers, goods-return logistics, caching,
and WebSocket communication.

---

## 🛣️ Engineering Roadmap

```text
COMPLETED
   ├── PHASE 20 — Poetry and dependency modernization
   ├── PHASE 21 — Shared test helpers and Ruff
   └── PHASE 22 — Customer financial core
        │
        ▼
PHASE 23 — Order funds and full-shipment settlement — verified
        │
        ▼
PHASE 24 — RU/ENG website, Russian by default
        │
        ▼
PHASE 25 — Minimal 1C integration (when access is available)
        │
        ▼
PHASE 26 — Controlled online test pilot
           No real sales or live payments
        │
        ▼
FURTHER DEVELOPMENT
   Prioritized from pilot feedback and business needs
   See docs/roadmap.md
```

---

## 👨‍💻 Project

Shop_ePower is a personal diploma project created and developed by **Alexander Morozov**.

The project has been built through an iterative engineering process with extensive architectural discussions, code reviews, technical planning, and development support provided by ChatGPT.

The primary goals of this project are:

- applying modern Django engineering practices;
- learning to make architectural decisions instead of copying solutions;
- designing a scalable and maintainable system;
- following Test-Driven Development;
- mastering Docker, PostgreSQL, Redis and Celery;
- creating a strong foundation for continued development after graduation.

---

<div align="center">

## ⚡ Thank You for Visiting Shop_ePower

**The diploma defense is a milestone — not the end of the project.**

Shop_ePower will continue to evolve as a long-term engineering and portfolio project.

</div>
