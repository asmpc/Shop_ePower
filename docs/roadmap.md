# Shop_ePower Roadmap

**English | [Русский](ru/roadmap.md)**

## Project Vision

Shop_ePower is evolving from a diploma e-commerce project into a
complete business platform for wholesale and retail sales.

The long-term goal is to build a modular trading system that includes
catalog management, inventory, order processing, customer financial
accounts, payment workflows, returns, logistics, reporting, and external
integrations.

The project evolves through small, tested and documented iterations.

------------------------------------------------------------------------

# Design Principles

These principles guide every architectural decision.

## Business First

Business processes drive architecture. Technology serves business
requirements, not the other way around.

## Evolution over Revolution ⭐

Working parts of the system are never rewritten simply because a
"better" design exists.

The architecture evolves incrementally: - preserve backward
compatibility whenever practical; - extend existing domains instead of
replacing them; - introduce new capabilities through new services and
models; - prefer gradual migration over large rewrites.

This principle allows the project to remain stable while continuously
growing.

## Test Driven Development

New functionality is accompanied by automated tests. Regression
protection is considered part of every feature.

During learning, the user edits application code and runs checks. Run only
the new test at each small TDD step, then the relevant module when a related
behavior is complete. Explain any additional targeted regression checks.
Keep stable shared database fixtures in `TestCase.setUpTestData()`;
request clients, authentication, cookies and mocks remain per test in
`setUp()` or the scenario itself. Small domain helpers prepare ordinary
fixtures; the operation under test and meaningful amounts stay explicit.
Local helpers remove repeated unchanged-state assertions. Labelled
`subTest` cases combine variations of one rule, resetting mutated fields
between cases. Before/after-shipment financial scenarios, LIFO, retries,
rollback and concurrent requests stay separate; do not mechanically apply
the shared fixture lifecycle to `TransactionTestCase`. Refactor from a
green module to a green module, then run the full suite at the checkpoint.

## Clean Architecture

Business logic belongs in services and domain layers rather than views
or templates.

## Domain Separation

Accounts, Catalog, Orders, Payments, Chat, Inventory and future
Financial modules remain clearly separated.

## Documentation First

Architecture, roadmap and deployment documentation evolve together with
the code.

## CI Before Merge

Every significant change should successfully pass automated quality
checks.

## One Logical Sprint = One Commit

Each completed logical sprint ends with a clean, meaningful Git commit.

------------------------------------------------------------------------

# Completed Phases

PHASES 1--19 established the project foundation: modular Django
architecture, catalog and inventory, order lifecycle, payment and
invoice workflow, chat, Docker, GitHub Actions CI, and engineering
documentation.

PHASE 20 modernized dependency management with Poetry, updated
Docker and CI integration, and aligned project documentation.

PHASE 21 standardized test infrastructure: centralized domain helpers,
removed duplication, unified fixture naming and test imports, and
introduced Ruff quality checks. Regression testing passed.

PHASE 22 established the customer financial core: personal and legal
accounts, an immutable transaction ledger, atomic balance services,
account lifecycle and audit history, read-only staff finance pages,
and bounded customer and staff lists. The complete test suite, Ruff,
Django checks, and migration-state check passed at phase closure.

------------------------------------------------------------------------

# Current Phase

## PHASE 24 --- RU/ENG Website Localization

Phase closed on 2026-12-10: customer/staff sections,
forms, messages, histories, admin labels, PDFs and emails support RU/ENG.
Russian is the default and explicit selection persists. Customer email uses
checkout language; staff notifications use Russian. Full regression passed:
1239 tests in 1645.142 seconds. Ruff and migration consistency passed;
PDFs were visually reviewed. Eight migrations change display metadata only.
Manual acceptance is confirmed and final layout corrections are checked.
The user rechecked and accepted the final layout. Changes are saved in the phase commit.
[Results and commands](phase-24-ru-en-localization.md#localization-next-session) ·
[Brief notes](localization-notes.md).
1C remains PHASE 25 pending database access; the test pilot remains PHASE 26.

On 2026-12-11, while 1C access is pending, tests were refactored with shared
domain fixtures, local unchanged-state assertions, `setUpTestData`, HTML
text normalization and attribute-based CSRF form parsing. Method count:
1242 → 1235 through labelled variants of identical rules; financial
invariants and concurrency checks remain separate. Selector pilot:
eight tests, 3.164 → 0.409 seconds.
Full regression: 1235 tests in 1093.464 seconds — OK; project-wide Ruff,
`makemigrations --check --dry-run` and `git diff --check` passed.

# Completed PHASE 23 — Verification History

## PHASE 23 --- Order Funds & Full-Shipment Settlement

Current work order (2026-12-03): [nine steps and checkpoints](phase-23-deposits-and-order-settlement.md#current-work-order).
Payment model protection is complete: nullable order, the at-least-one-reference
constraint and migrations 0012/0013. The user confirmed 14 model/history tests,
scoped Ruff and no outstanding model migrations. Both-language diagrams are updated;
the user confirmed the website database migration check on 2026-11-11.
The checkpoint also passed 86 related tests in 138.452 seconds, orders/payments
Ruff and git diff --check (LF/CRLF warnings only); that model checkpoint preceded
the full account-funding regression below.
The model checkpoint is committed. The account receipt service is implemented:
17 new-module tests and Ruff pass; related services passed during refactoring.
Page/API compatibility and staff account-receipt POST passed related checks.
Compatibility step 3 is complete: no-order Invoice guards and own-history API
coverage pass; receipt-service/client modules now contain 18/7 tests respectively.
Step 4 is implemented: account summary, orderless receipt form, preserved search
and safe return links, retry/amount/permission checks and collapsed transaction paging.
The user confirmed focused tests, related modules, Ruff and manual navigation/history checks.
The full account-funding checkpoint passed on 2026-11-11: **1002 tests in
1215.051 seconds**, project-wide Ruff and git diff --check (LF/CRLF warnings only).
The account-funding checkpoint is committed. Step 5 is complete: histories retain
expansion, payment/order return context is preserved, and summary boundaries are covered.
The user confirmed 99 related tests in 123.751 seconds, 6 summary tests, Ruff and
git diff --check. At that order-UI checkpoint, the latest full run was 1002.
Receipt correction services and website are implemented: amount/currency/account
consistency, orderless/post-shipment behavior, reason/history, permissions, retries
and return context. Account links to paid/manual receipts filtered by account ID.
Confirmed: 56 related tests in 59.639 seconds; 29 service/website tests in
38.584 seconds (18 + 11), Ruff and git diff --check (LF/CRLF warnings only).
On 2026-11-12, the receipt-cancellation API passed 11 tests in 9.371 seconds,
API Ruff and diff. Step 6 is implemented at service/website/API level.
Registered by now shows the deposit author's username in payment detail/order
receipt history; Changed by retains the cancellation author. Related data are
loaded with select_related. Confirmed: 49 related tests in 79.340 seconds,
Ruff and diff; the website correction module now has 13 tests.
Full regression passed on 2026-11-12: **1047 tests in 938.154 seconds**,
project-wide Ruff and git diff --check (LF/CRLF warnings only).
Before committing: visually confirm author labels and review the staged diff.
Current sequence: invoice line snapshots complete → pre-shipment item edits → final verification.
Agreed on 2026-11-18: managers/admins may edit order items only in `PROCESSING`,
after taking the order into work. `NEW` must first move to processing;
editing after recorded shipment remains forbidden.
Agreed on 2026-11-20: removal of the last line is forbidden; rejecting the entire
order uses cancellation. The guard and selected-line removal are implemented
and scoped-tested as of 2026-11-22.
Agreed on 2026-11-20: order reductions automatically release assigned prepayment
above the revised total back to available funds (700 → 500 frees 200).
Retain actual receipts and original financial history; stock/total changes,
partial release and linked audit records are atomic. Implemented for quantity
reduction on 2026-11-20 through reversal and a smaller retained-source assignment,
and connected to selected-line removal on 2026-11-22.
LIFO is agreed: newest assignments first, then newest originally
used receipt portions within them; retain earlier sources and do not reassign
unrelated available funds.
Agreed on 2026-11-12: partial payouts from available funds are allowed, up to
that balance. The payout workflow is implemented as recorded below.
Payouts are forbidden while the selected account has shipment debt. Staff must
explicitly settle that debt by assigning funds before paying out the remainder;
there is no automatic debt settlement. Managers and administrators may both
confirm actual payouts; retain the author and display their username.
Staff may choose cash or bank transfer independently of the receipt method;
retain the original receipt method and record the actual payout method separately.
Payout sources use LIFO: newest free deposit portions first; order assignments
retain FIFO. Paid-out portions cannot fund new assignments or payouts. A receipt
used for an actual payout cannot be cancelled as erroneous.
Checkpoint 2026-11-16: PAYOUT, CustomerPayout, CustomerPayoutSource and the manual
payout service are implemented. Scoped and related tests, Ruff and migration
checks passed; the user applied migrations to the website database.
Website payouts and return context passed scoped/manual checks; account history
and Payments show the author. The combined receipt/payout list uses status filtering,
shared database pagination (20) and search-first loading. Redundant Movement type
and its selector argument are removed. All 73 related tests, scoped Ruff and
whitespace checks passed on 2026-11-17. Captions are aligned. Full regression:
1107 tests in 1293.752 seconds on 2026-11-17; project-wide Ruff passed.
Website checkpoint e2bfbb4 is published on dev. The payout API is implemented:
POST /api/payments/manage/accounts/{account_id}/payouts/. On 2026-11-18 all
120 payment API tests passed in 150.844 seconds, including 13 payout tests;
scoped Ruff and whitespace checks passed. Permissions, author/reason, replay,
key conflicts, debt/balance refusals, missing account and invalid amount/method
are covered. This scoped run does not replace the latest full-project result.
Payment website route unification is complete; invoice snapshots/item edits are next.
Journal statuses are Paid / Returned / Cancelled. Returned is a payout projection;
Pending is retired from active PaymentStatus; the default is PAID, with
CANCELLED retained for receipt correction. MANUAL is the sole active provider.
Legacy mock pages, manual status-change/reset website/API actions and services
are removed. Historical values remain readable, including the archive mock
filter. Migration 0019 changes field choices/default only; real online payments
remain a future integration through the financial core.
The nine legacy-test failures are resolved; mixed pagination and the initially
hidden history are verified. The full-project regression checkpoint passed.
Payment website routes now use `/shop/payments/`; the `payments` namespace
and `/api/payments/` API routes are preserved. Three hard-coded mock paths were updated.
On 2026-11-18 the user confirmed the existing mock-payment tests, payment/finance
modules, staff order-detail tests and payout API tests, scoped Ruff, Django system
checks and `git diff --check`. The journal and return links preserving account/order
filters were also verified manually.
New invoice snapshots are implemented; 0018 is applied and a new invoice PDF
is manually verified; 454 related tests passed. Subsequent editing progress is recorded below.
InvoiceItem, atomic line copying and PDF use of invoice.items are implemented.
The related service/PDF modules, Ruff and migration-state checks passed;
reissue and rollback after saving the first line passed individually on 2026-11-18.
Agreed on 2026-11-18: skip legacy demonstration invoice backfill. The user applied
0018 to the development database and manually verified a new order/invoice PDF.
Older invoices without snapshots will not receive product rows automatically.
Checkpoint 2026-11-18: **454 related tests passed in 425.268 seconds** —
payments, payment APIs and staff order-detail tests. Project-wide Ruff and
`git diff --check` passed (LF/CRLF warnings only). This is scoped regression;
the full-project run reported at that checkpoint was 1107.
Checkpoint 2026-11-22: **130 related tests in 89.038 seconds**.
Includes 42 history/editing tests (41 service, one model), 40 assignment,
19 shipment, eight checkout, one reservation and 20 pricing tests.
Order-module Ruff and whitespace checks passed; migration state was checked earlier.
Reduction, removal and addition have atomic reservations, total recalculation
and ADDED/REDUCED/REMOVED history; the last line is protected.
Addition always creates a new batch, recalculates supplier pricing/markup and
the order owner's discount, compares confirmed_unit_price and requires confirmation
again on price changes. Missing current supplier prices reject addition.
Existing prices/reservations, assigned prepayment and available funds remain.
Coverage includes insufficient stock, quantity/price types, permissions, status,
invoice, reason and rollback. LIFO excess release, retained-assignment cancellation
and shipment after an edit with repeated completion are also verified.
Second-batch and addition-source fixtures use helpers.
Checkpoint 2026-11-23: **52 related website tests in 61.226 seconds**,
scoped order-module Ruff, whitespace and manual checks passed.
Quantity reduction and removal use separate, initially collapsed forms beneath
each order line. Errors retain the expanded selected form and input; Cancel
closes it without submission. Source-list filters/page survive the return.
Reduction has a minimum of 1; removal counts order lines and protects the last.
Direct action GETs return to the order; the standalone templates are removed.
Migration 0023 is applied to the website database in web.
Payment actions now opens receipt/assignment forms inline, preserving input and
operation keys on errors. Receipt and assignment remain separate actions.
The subsequent 2026-11-23 checkpoint passed **79 tests in 88.412 seconds**;
orders/payments Ruff and whitespace checks passed (LF/CRLF warnings only).
The run includes the restored reduction/removal routes used by inline forms.
Shipment confirmation now opens below Order actions and blocks other page
interaction. Cancel/Esc close it without changing the order; confirming shipment
sends the POST. Checkpoint 2026-11-23: 36 staff order-page tests in 77.028 seconds,
file-scoped Ruff, whitespace and manual checks passed.
With an issued invoice, quantity/removal buttons stay visible and expand a notice
that the invoice must first be cancelled; cancellation makes the forms available.
The server-side editing guard remains. Latest related run on 2026-11-23:
53 tests in 81.790 seconds, orders Ruff, whitespace and manual checks passed.
Account money forms and Payments return context are complete; the earlier
2026-11-24 checkpoint passed 62 related tests and a full 1182-test run.
Batch item addition is now implemented: one shared reason, customer-price and
stock previews, retained draft rows through search/selection/pagination/removal,
and atomic confirmation through add_order_items. Each saved line has its own
price snapshot, reservations and history entry with the shared reason and actor.
The related regression passed 111 tests in 153.416 seconds; the full suite passed
1200 tests in 1262.037 seconds on 2026-11-24. Project-wide Ruff,
model/migration consistency (No changes detected) and whitespace checks passed.
Batch addition is committed as `835daed`. Staff change history is implemented
and checked on 2026-11-25: order-scoped snapshots with usernames/private reasons,
collapsed display, 20-entry pages, expansion and preserved list-return context.
One selector test, five history-view tests and seven related modules passed;
orders Ruff, whitespace and manual display/collapse checks passed.
See [staff history](phase-23-deposits-and-order-settlement.md#order-item-change-history).
The website customer indicator is complete: Order updated in My Orders and
detail, owner scoping, private reasons, Exists flags without per-row history
queries, and retained status/page/navigation. Seven indicator tests and the
combined 36-test run passed in 34.759 seconds on 2026-11-25; orders Ruff,
whitespace and manual display checks passed.
See [customer indicator](phase-23-deposits-and-order-settlement.md#customer-order-change-indicator).
The quantity-reduction API is complete: manager/admin success, customer denial,
required reasons, quantity/status/invoice/shipment guards and retained audit.
Eight targeted tests and 88 related tests, api/orders and orders Ruff, and
whitespace checks passed on 2026-11-25.
See [quantity API](phase-23-deposits-and-order-settlement.md#order-item-quantity-api).
Item removal is also complete: selected-line deletion, stock/reservation release,
original author/reason, final-line protection and all editing guards.
At the 2026-11-25 removal checkpoint, the shared module had 16 tests; 96 related tests,
api/orders and orders Ruff and whitespace checks passed on 2026-11-25.
See [editing APIs](phase-23-deposits-and-order-settlement.md#order-item-removal-api).
The batch-addition API is now complete: a nonempty item list, one shared reason,
confirmed customer prices, row validation and whole-batch rollback. The shared
API module has 29 tests. The 109-test related run passed in 89.852 seconds and
the full run passed 1242 tests in 1057.890 seconds on 2026-11-26; project-wide
Ruff, migration consistency (No changes detected) and whitespace checks passed.
See [batch API](phase-23-deposits-and-order-settlement.md#order-item-batch-addition-api).
History and item-editing APIs are committed as `6da4d12`.
Account-to-customer-orders navigation is complete as of 2026-12-01: exact
customer_id, All, retained context in Apply/Reset, pagination and Open → Back,
and a validated Back to account with account-search parameters. Invoices waiting
counts only the selected customer's active orders without an issued invoice.
**52 related tests in 80.826 seconds**, finance/orders Ruff, git diff --check
and manual checks passed. Models and relationship diagrams are unchanged.
See [account-to-orders navigation](phase-23-deposits-and-order-settlement.md#account-customer-orders-navigation).
**1214 tests passed on 2026-12-03 in 1284.832 seconds.**
Project-wide Ruff, `makemigrations --check --dry-run` (No changes detected)
and `git diff --check` passed; only LF/CRLF warnings remain.

PHASE 23 implementation and acceptance checks are complete; the result is
committed and published as `9497e98`. The full run includes eight financial/
invoice concurrency tests, the invoice issuance race fix and two direct
order/account navigation tests. The main manual money workflow and its repeated
current-database reconciliation both passed with Issues: 0.
See [the verified phase result](phase-23-deposits-and-order-settlement.md#phase-23-final-checkpoint).

By user decision on 2026-12-03, 1C work, including contract preparation, moves to
PHASE 25 until the existing database becomes accessible. The initial scope is
**1C → Shop_ePower: in-stock products and their prices**. Configuration/release,
price types and meaning, availability data and transport will be clarified then.

Status: complete and published as `9497e98`; RU/ENG localization is next.

Completed first step (2026-10-13): new orders record their owner's matching
personal or legal customer account. Checkout rejects a missing account.
The nullable relation preserves existing demonstration orders without
automatically assigning accounts. The full suite of 685 tests passed.

Connect an order, its confirmed payment or customer funds, its full shipment,
and any remaining debt through explicit, idempotent records. In the current
workflow, `Complete order` is intended to confirm full shipment. Introduce
a shipment record so this action can create debt once, without treating
the order status alone as a financial event. Managers and administrators
need a bounded, paginated list of shipped orders with unpaid balances, with
customer and shipment details. Partly paid orders remain visible until fully
settled. Initially, payments occur only in the office or by bank transfer.
Clarified on 2026-10-14: checkout records the customer's payment preference
on the order but creates no `Payment`. An order awaiting payment is not a
pending money receipt, and this distinction requires no new shipment status.
An authorized employee records an actual receipt and its amount; the manual
confirmation creates a `PAID` payment and one idempotent account credit
atomically. An invoice is issued from the order independently of receipts.
Selecting office payment at checkout creates no payment; confirming money
actually received in the office creates one. These are separate test cases.
Invoice issuance and allocation create no `Payment`; an invoice is optional.
Receipt confirmation never marks an order paid or settles debt automatically.
Clarified on 2026-10-15: a manager or administrator separately assigns
available funds to an order, including before shipment. Assigning 100 from
an available balance of 100 leaves zero freely available and zero debt before
shipment. Resetting that order payment releases the 100 for reuse without
voiding the actual receipt. A non-blank reason, actor, time, and append-only
history are required. Fulfillment and order payment state remain independent;
an unpaid shipped order remains `COMPLETED`. Shipment must account for
previously assigned funds once, without deducting them a second time.
Cancelled orders reject new payment assignments and release assigned funds
to the customer's available balance; cancellation does not prove a payout.
Manual actual refunds of office cash and bank-transfer receipts are required
in PHASE 23. An authorized employee separately confirms the real money-out
event, records its amount and reason, and decreases available funds atomically
with its history. Funds retained on the balance remain reusable. Only
provider-driven online withdrawals/refunds are deferred.
Correcting a fictitious receipt is separate: undo its dependent assignments
before reversing its credit. Do not use order-payment reset to reverse a
real receipt. Remove active `FAILED` payment paths, controls, and API actions;
use order cancellation to block payment, not a fictitious failure status.
Preserve historical records and applied migrations. Customers see their own
available funds, order-assigned prepayment, and debt without double counting,
separately for personal and legal accounts.
Each order is bound at creation to its owner's matching personal or legal
account; later financial operations use that recorded account.
One order may receive several confirmed payments while full shipment happens
only once. An issued invoice records the full order total at issue time;
partial receipts are separate payments and do not rewrite the invoice amount.
Payments may reference the invoice they were made against, while office
receipts may have no invoice. Historical links survive invoice replacement.
PHASE 23 includes manager edits to order items before shipment,
even after partial payment: confirmed receipts stay unchanged. An issued
invoice must be explicitly cancelled before the edit and replaced afterward;
the order total and stock reservations must remain consistent. Post-shipment
item edits are deferred. Every successful pre-shipment edit requires a reason
and an append-only record of who changed what, when, and how the order total
changed. The manager agrees the edit with the customer outside the website;
PHASE 23 adds no in-app customer approval workflow.
Adding more of an existing product creates a separate order line with a
validated current selling-price snapshot and its own reservations; the
original price batch stays unchanged. Recalculate and show the new selling
price to the manager for confirmation before adding the line.
For batch addition, enter one shared reason for the entire set, not a separate
reason for each product. Preparation does not change the order or reserve stock.
Confirm the whole set atomically; each saved line retains that shared reason
and actor in its own history entry. A failed line rolls back the whole set.
For reductions, the manager selects the exact order line/price batch;
the system does not pick which price or reservations to remove.

Design the shipment model so partial shipments can be added later, but do
not build a partial-shipment UI in this phase. Adapt receipt and invoice
workflows incrementally while preserving historical data and audit records.
Do not convert legacy pending payments into received money implicitly.
Completed foundation and invoice block (2026-10-17): HTML and API checkout
save `Order.payment_method` without creating a payment. Manual online-method
confirmation is not enabled. The atomic `record_manual_order_payment` service
records an actual office or bank receipt with one idempotent account credit;
its website/API registration interface remains to be connected. `Payment.order`
allows several payments, and the transitional `deposit_transaction` link
prevents legacy reset-to-pending from undoing a credited receipt. Legacy
records are not credited implicitly. Active `FAILED` paths have been removed.
`Invoice.payment` is optional and `Invoice.order` allows document history,
with a database constraint permitting only one issued invoice per order.
Managers and administrators can issue and cancel invoices on the website and
through the API. Cancellation requires a reason and preserves its actor,
time, and document number; replacement creates a new document and number.
Clients can read and download their own invoices without a payment. Staff
order details show invoice history in pages of 20 with PDF links and preserved
list-return context. These document actions create neither receipts nor debt.
The user reports the full project test suite passing; Ruff checks and migration
drift checks pass. Manual website invoice and history checks also pass.
Pre-shipment assignment milestone (2026-10-18): `OrderFundAssignment` and
`OrderFundAssignmentSource` retain the order/debit link and each deposit
portion used. Active staff explicitly choose the order and amount; the
service selects eligible unused deposit portions FIFO within the same
account and currency. Available funds decrease without creating debt.
Whole selected assignments can be released with a required comment and a
linked ledger reversal; original assignments/sources remain in history and
released funds are reusable. Historical reversed assignments do not consume
the order amount or deposit capacity. A same-key retry is idempotent, while
conflicts and a different-key second cancellation are rejected.
Authorized manager order cancellation and customer cancellation of their own
new order automatically release active assignments atomically with status
and stock changes. Customers still cannot manually cancel assignments.
The user reports the assignment-service and existing cancellation/workflow
modules and scoped Ruff checks passing. The subsequent full run passed
760 tests on 2026-10-19, before the new shipment-foundation changes.
At that checkpoint, staff receipt/assignment interfaces, post-shipment
assignment/removal, shipment obligations, receipt correction and manual payout
remained open; subsequent service milestones are recorded below.
Shipment foundation (2026-10-19): `OrderShipment`, `OrderShipmentItem` and the
debt-only `FUNDS_APPLICATION` finance primitive are implemented; the user reports
their module tests and scoped Ruff checks passing. The separate
`OrderFundApplication` is implemented; its three model tests and scoped Ruff
checks pass. At that checkpoint, completion was not yet connected to the
financial workflow. The implemented service and its connection were verified
on 2026-10-20 below.
Scope decision (2026-10-19): preserve one shipment per order and add explicit
confirmation before `Complete order`. No shipment correction/reopening,
replacement shipment or shipment-reversal interface is included in PHASE 23.
Server permissions, validation, atomicity and retry safety remain required.
Goods returns remain deferred; agreed money correction/refund actions are
separate and do not reopen shipment.
Full-shipment milestone (2026-10-20): `complete_order_shipment()` atomically
creates the shipment, item snapshots, full debt and application of active
prepayment, then completes the order. Authorized retries return the existing
result. The existing website/API status actions delegate to it; the website
asks for confirmation and unauthorized completion POSTs receive 403.
The user reports 19 service tests, related modules, scoped Ruff, migration-drift
checks and a full **796-test** run passing. Runtime migrations were applied;
manual unpaid-order completion created the full debt with unchanged available
funds. Independent concurrent-workflow coverage remains open.
Post-shipment assignment/removal milestone (2026-10-22): a completed order
requires a matching recorded shipment. Explicit assignment atomically records
the available-funds debit, FIFO sources and debt application within the order's
remaining amount. Whole selected removal requires a reason, reverses application
and assignment together and preserves `COMPLETED`, the receipt and history.
The user reports the assignment-service module and scoped Ruff passing:
same-key retries, limits with unrelated debt, missing shipment, rollback and
reuse after cancellation are covered. At that service checkpoint the latest
full-suite result was 796 tests on 2026-10-20; no website money-action
verification was claimed.
Staff website receipt milestone (2026-10-22): managers/admins register office
or bank funds from the order page through the atomic receipt service; no
automatic assignment, debt settlement or invoice is created. The form retains
its operation key on validation/service errors. Tests cover role denial,
same-key retries/conflicts and filtered/paginated list-return context.
The user reports receipt-view/service and manager-order-view modules plus scoped
Ruff passing. Manual website checks confirmed form opening, return and receipt
registration: available funds increase by the received amount; debt is unchanged.
Staff assignment/cancellation website milestone (2026-10-25): forms delegate
to the existing atomic services before/after shipment. Paginated assignment
history retains cancellation reasons/actors; cancelled entries have no cancel
link. Reasons are required, customer POST is forbidden, same-key retries are
safe and a new-key second cancellation is rejected. Links and hidden next fields
preserve order-list filters/pages through submission and return. The user reports
all 13 cancellation-view tests, related assignment-view/selector and existing
manager-order-view modules, and Ruff passing. Manual assignment/cancellation and
list-filter preservation were confirmed. The subsequent full suite passed
**846 tests in 1025.223 seconds on 2026-10-25**; git diff --check reported only
LF/CRLF warnings, with no whitespace errors. Independent concurrency tests remain open.
Staff money API milestone (2026-10-28): receipt, assignment and whole-assignment
cancellation delegate to the same services as the website. Mandatory caller keys,
non-blank cancellation reasons, staff roles, retries/conflicts, limits and
post-shipment debt restoration are covered by 25 new tests (8/9/8).
The user reports related order/payment API and receipt/assignment service modules,
Ruff and diff checks passing. No new models/migrations or manual API verification
are claimed. The post-API full suite passed **871 tests in 1076.950 seconds
on 2026-10-28**. Project-wide Ruff passed; diff checks report no whitespace
errors, only LF/CRLF warnings. Independent concurrency checks remain open.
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

The shipped-unpaid list is published in commit `c7abdc5`.
Agreed on 2026-11-09: a manager or administrator cancels an erroneous manual
receipt with a required reason, reversing its credit and changing the original
Payment from `PAID` to `CANCELLED` with history retained atomically. First undo
any dependent assignments. No reset to `PENDING` and no actual payout occur.
A later valid receipt is a new Payment. The basic cancellation service now has
12 passing tests; the existing receipt module, scoped Ruff and diff also pass.
Coverage includes dependency/retry guards, history, roles and atomic rollback.
Credit-link consistency, post-shipment and concurrency tests and cancellation
interfaces remain open; no new full-suite result is claimed.
At the user's request, first improve staff financial UI: green available account
funds on the unpaid-shipment list; a compact order summary before money actions;
collapsed receipt/assignment histories with independent 20-entry pagination and
preserved filters/Back links. Summary totals must not depend on the history page.
Available funds belong to the shared customer account; debt is shipment-specific.
As of 2026-11-10 the order summary/action rows and three collapsed histories are
implemented; the user confirmed order/invoice modules and manual checks. Receipt
paging (20 entries), independent totals and preserved context passed focused
tests; expansion after page changes remains open. No new full regression claimed.
Orderless account funding, inline receipt/payout forms, receipt correction and
the combined Payments journal are implemented. Personal/legal accounts and
safe return context remain separate. New invoice snapshots and pre-shipment
quantity reduction/removal/batch addition are implemented.
Website batch addition is committed as `835daed`. Staff order-change history
passed scoped checks on 2026-11-25. The fully green checkpoint on 2026-11-26
contained 1242 tests and took 1057.890 seconds.
The website customer indicator passed seven targeted tests and the combined
36-test run in 34.759 seconds on 2026-11-25, orders Ruff, whitespace and
manual checks. The quantity-reduction API subsequently passed eight targeted
tests and 88 related tests, api/orders and orders Ruff and whitespace checks.
At the removal checkpoint, the shared module had 16 targeted tests and
the 96-test related run, api/orders and orders Ruff and whitespace checks passed.
Batch API is also complete: 29 targeted API tests and 109 related tests
in 89.852 seconds, then the full 1242-test run in 1057.890 seconds on 2026-11-26.
Project-wide Ruff, migration consistency and whitespace checks passed.
History and APIs are committed as `6da4d12`; account-to-orders navigation as
`f275fd1`. Navigation passed 52 related tests in 80.826 seconds and manual checks.
Legacy-payment cleanup is implemented. Final full regression passed on 2026-12-03:
1214 tests in 1284.832 seconds, project-wide Ruff, migration consistency and
whitespace checks. The agreed 8 concurrency scenarios, invoice issuance fix,
direct order/account navigation, manual money workflow and reconciliation are
included in the verified result, committed and published as `9497e98`.
The 1C product/price-import contract is deferred to PHASE 25 until access is available.
Application changes/checks remain user-run; diagrams change when model links do.
PHASE 23 implementation and acceptance checks are complete; the final checkpoint is published.
See the [model diagrams and settlement example](phase-23-deposits-and-order-settlement.md#order-funds-models)
and the [English README model map](README.en.md#order-funds-models).
Existing debt allocation cannot be reused before an order has debt. Source
traceability is retained for assignments, receipt correction and payouts;
the agreed concurrency block is checked.
The detailed phase plan and its published Russian version record the current boundary.
Application code, tests, and migrations remain user-edited and user-run.
The exit goal is a verified order-to-money workflow.
1C access and import-contract preparation are not PHASE 23 exit prerequisites.

See [the PHASE 23 design draft](phase-23-deposits-and-order-settlement.md).

------------------------------------------------------------------------

# Priority Path to the Online Test Pilot

## PHASE 24 --- RU/ENG Website Localization

Russian by default, persistent RU/ENG selection, complete customer/staff UI,
forms, messages, statuses, confirmations and histories. Audit PDFs/emails and
Cyrillic rendering; build catalogs in development/Docker/CI. Preserve navigation,
financial behavior and technical identifiers. Use compact section checks and
full regression. All 1239 tests passed on 2026-12-10; manual acceptance and final
layout corrections are confirmed. The phase closed on 2026-12-10.
See the [plan and acceptance criteria](phase-24-ru-en-localization.md).
This priority replaces the previous numbering of future phases 24/25.

## PHASE 25 --- Minimal 1C Integration

Deferred by user decision on 2026-12-03 until the existing 1C database
becomes accessible. Contract preparation starts this phase.

- initial scope: receive in-stock products and their prices from 1C;
- once access is available, clarify configuration/release, price types and meaning,
  availability data, product matching and transport;
- agree the contract and implement idempotent imports on test data, validation,
  error reporting and reconciliation;
- availability updates must account for website reservations; new prices must
  preserve existing order-item and invoice snapshots;
- order, shipment and money exchange is outside the initial scope.

## PHASE 26 --- Controlled Online Pilot

- deploy a clearly labelled test environment reachable over the internet;
- allow demonstration and testing without real sales or live payments;
- prepare access control, HTTPS, backups, logging, and a rollback path;
- verify the 1C product/availability/price import, catalog display and complete
  website order-to-money workflow before inviting users.

------------------------------------------------------------------------

# Deferred After the Online Test Pilot

The following work remains in the roadmap but is not a prerequisite for
the test pilot. Its order and phase numbers will be decided from pilot
feedback and real business needs. Safety requirements for the pilot itself
remain in PHASE 26 and are not deferred.

## Business Capabilities

-   return requests
-   warehouse inspection
-   stock recovery
-   write-off workflow
-   exchange workflow
-   broader refund processing connected to product returns; manual actual
    office cash and bank-transfer refunds are already required in PHASE 23
-   provider-driven online withdrawal/refund requests and automation
-   advanced balance-reservation workflows; basic order prepayment
    assignment and release are already required in PHASE 23
-   approval workflow
-   reconciliation
-   partial-shipment UI and advanced allocation rules
-   complex mixed-payment checkout and external-provider integration;
    separate office and bank receipts for one order remain in PHASE 23

## Engineering and Growth

-   developer environment improvements;
-   advanced Git practices;
-   production deployment for real sales, distinct from the test pilot;
-   expanded CI/CD and release automation;
-   performance work and Redis caching when measurements justify it;
-   WebSockets and real-time features;
-   invoice revisions;
-   expanded 1C and supplier integrations beyond the minimal exchange.

------------------------------------------------------------------------

# Long-Term Vision

Shop_ePower should eventually become a complete business platform
capable of supporting:

-   customer financial accounts;
-   warehouse management;
-   reverse logistics;
-   ERP integrations;
-   real-time communication;
-   international deployment;
-   scalable architecture for future growth.

------------------------------------------------------------------------

# Continuous Backlog

These initiatives are intentionally not tied to a specific phase and
will be implemented when appropriate:

-   Security Hardening
-   Audit staff-only pages that return HTTP 200 with an empty queryset to
    unauthorized users; deny access explicitly instead.
-   Observability & Monitoring
-   Business Analytics
-   Loyalty Program
-   Marketplace Features
