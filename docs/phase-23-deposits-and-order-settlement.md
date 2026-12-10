# PHASE 23 — Order Funds and Full-Shipment Settlement

**English | [Русский](ru/phase-23-deposits-and-order-settlement.md)**

Status: complete and published on 2026-12-03 as `9497e98`.

**1214 tests passed on 2026-12-03 in 1284.832 seconds.**
Project-wide Ruff, `makemigrations --check --dry-run` (No changes detected)
and `git diff --check` passed; only LF/CRLF warnings remain.

Receipts, assignment/release before and after shipment, full-shipment settlement,
receipt correction, manual payouts, invoice snapshots, pre-shipment item edits,
staff/customer balances and navigation are implemented on the website/API.
Eight new concurrency scenarios, the invoice race fix and two direct
order/account navigation tests are included in the full run.
The main manual money workflow and repeated read-only reconciliation reported
Issues: 0. No unfinished RED remains.

See [the final checkpoint](#phase-23-final-checkpoint).
Model diagrams are unchanged. Earlier dated sections retain the decision/test history.

Next: [PHASE 24 — RU/ENG website localization](phase-24-ru-en-localization.md),
Russian by default. Priority updated on 2026-12-03; plan saved on 2026-12-04.

1C work, including contract preparation, is deferred by user decision to PHASE 25
until access to the existing database is available. The initial scope is
1C → Shop_ePower: in-stock products and their prices.
PHASE 26 remains a controlled internet pilot without real sales/live payments.

Implementation history: [nine steps and checkpoints](#current-work-order).

## Completed Steps and Current Implementation Boundary

As of 2026-10-17:

- New orders record their owner's matching personal or legal customer
  account. Missing accounts reject checkout without implicit account
  creation. The nullable relation preserves old demonstration orders.
- Website and API checkout save `Order.payment_method` without creating a
  `Payment`, invoice, or ledger operation. Unsupported online checkout and
  on-receipt payment for shipping are rejected.
- `Payment.order` permits several payments per order. The atomic
  `record_manual_order_payment` service creates a confirmed receipt and one
  idempotent account credit through `Payment.deposit_transaction`. Receipt
  retries, conflicting keys, rollback, and staff permissions have tests.
  The staff website/API receipt-registration interface remains to be connected.
- Legacy `reset_payment_to_pending()` rejects a payment linked to a financial
  deposit. This protects the receipt; it does not implement removal of an
  order fund assignment. Legacy records are not credited implicitly.
- Active `FAILED` statuses, actions, controls, and API paths have been removed.
  Historical records and applied migrations are not rewritten.
- `create_invoice_for_order()` issues the full order amount without requiring
  a payment; the current issue workflow requires `PaymentMethod.INVOICE`.
  `Invoice.payment` is optional. `Invoice.order` permits document history,
  with a conditional database uniqueness constraint allowing only one
  `ISSUED` invoice per order.
- Managers and administrators can issue and cancel invoices on the website
  and through the API. Cancellation requires a reason and preserves its
  actor and time. Reissue retains the cancelled document and number and
  creates a new document with a new number. These document actions do not
  create receipts or change account balances or debt.
- Clients can read and download their own invoices by invoice ID without
  a payment; foreign documents are inaccessible. Staff order details show
  the current invoice and a history with cancellation details and PDF links.
  History uses pages of 20 and preserves the list-return context.
- The user reports the complete project test suite passing. Ruff and
  migration-drift checks pass; manual website invoice and history checks
  pass. No mass formatting was applied: intentional multiline layout is
  retained, while `ruff check` remains required.

As of 2026-10-18, the pre-shipment assignment milestone is implemented:

- `FUNDS_ASSIGNMENT` and `record_customer_funds_assignment()` decrease
  available funds without creating debt. `OrderFundAssignment` links the
  order, amount, and unique financial debit; `OrderFundAssignmentSource`
  records each deposit portion used. Database constraints require positive
  amounts and one source row per assignment/deposit pair.
- `assign_order_funds()` lets an active manager or administrator select an
  order and amount. It locks the order and account, validates account owner,
  type and currency, enforces available-funds and remaining-order limits,
  and atomically records the debit, assignment, and sources. Eligible deposit
  portions are selected FIFO by `created_at`, then `pk`; already used portions
  and reversed deposits are excluded. No debt is created before shipment.
- `cancel_order_fund_assignment()` releases one whole selected assignment
  with a required non-blank comment. An additional ledger `REVERSAL` records
  its reason, actor and time; the original assignment and source rows remain.
  Order/source-capacity calculations exclude reversed assignments, so released
  money can be assigned again without changing the receipt or other
  assignments. Identical retries return the original result; conflicting
  keys and a new-key second cancellation are rejected.
- Manager order cancellation and customer cancellation of their own `NEW`
  order release active assignments within the same transaction as status and
  stock changes. Failure rolls back the cancellation. Customer-triggered
  release uses the private internal helper after order permissions are
  checked; customers still cannot manually cancel an individual assignment.
  The financial history retains the initiating user and actor type.
- The user reports 31 assignment-service tests, the existing cancellation
  and manager-workflow modules, and scoped Ruff checks passing. Model tests
  and migration-drift checks also passed during this milestone. The last
  reported full-project run at that milestone was 720 tests on 2026-10-17.
  The subsequent full run and shipment foundation are recorded below.
  Checks are user-run.

As of 2026-10-19, the shipment foundation is implemented:

- Before these new changes, the user ran the full suite: 760 tests passed.
- `FUNDS_APPLICATION` and `record_customer_funds_application()` reduce only
  debt, without debiting available funds again. Tests verify balance deltas,
  rejection above current debt and idempotent retry; the financial-service
  module and scoped Ruff checks pass.
- `OrderShipment` links the order/account, full obligation transaction, amount,
  currency, actor and date. Constraints require a positive amount, one shipment
  per order for this phase and unique use of the debt transaction.
- `OrderShipmentItem` stores its source order line and independent snapshots.
  Constraints require positive quantity and a unique shipment/order-line pair.
  Model-module tests and scoped Ruff checks pass, including snapshot independence.
- `OrderFundApplication` is implemented with positive-amount and unique
  financial-entry constraints. Its three model tests and scoped Ruff checks pass.
  The low-level application primitive does not itself validate order assignments.
  At that checkpoint, completion still only changed status; connection of the
  shipment service was verified on 2026-10-20 below. Model tests alone are not
  proof of full orchestration, historical-edit protection or concurrent safety.

As of 2026-10-20, full shipment is connected and verified:

- `complete_order_shipment()` locks and reloads the order/account, checks staff
  rights, current status, matching account owner/type/currency, non-empty items,
  the saved total including shop-paid delivery, and the active-assignment limit.
- One atomic operation creates `OrderShipment`, item snapshots, the full
  `DEBT_INCREASE`, and `FUNDS_APPLICATION` entries/links for active prepayment,
  then sets `COMPLETED`. Already assigned funds are not debited again.
  Cancelled assignments remain historical and are not applied.
- An authorized retry returns the existing shipment. Failure to create an
  application rolls back shipment, snapshots, obligation and application while
  preserving earlier receipts/assignments.
- Existing `update_order_status_by_manager()`, website and API completion now
  delegate to this service. The website form uses browser confirmation;
  customer completion POSTs receive 403 before order lookup. Other status
  changes retain their existing workflow.
- The user reports 19 shipment-service tests and related workflow, staff-page
  and API modules passing, together with Ruff and `makemigrations --check --dry-run`.
  The full project run passed **796 tests in 709.375 seconds on 2026-10-20**.
- The user applied runtime migrations `finance.0002–0003` and
  `orders.0012–0022`, then manually confirmed that completing an unpaid order
  records the full debt with unchanged available funds in the staff read-only
  account page. Prepayment scenarios are service-tested, not a claim that
  receipt/assignment forms exist. Manual cancellation of the browser dialog
  has not been separately reported.

As of 2026-10-22, post-shipment assignment/removal services are implemented:

- `assign_order_funds()` accepts a completed order only with its matching
  shipment. A new assignment atomically debits available funds, retains FIFO
  deposit sources and applies the amount to the recorded shipment's debt.
  The remaining-order limit still applies even when unrelated account debt
  and available funds are sufficient. The order stays `COMPLETED`.
- Whole selected assignment removal requires a reason. It first reverses the
  debt application, then reverses the assignment debit, restoring the
  corresponding debt and available funds without reversing the real receipt,
  shipment obligation or completed order. Historical rows are retained.
- Sequential tests cover same-key retries, missing shipment, amount limits,
  rollback of assignment/application and rollback between the two cancellation
  reversals. Released funds can be assigned again; reversed history does not
  consume order or deposit capacity.
- The user reports the complete assignment-service module and scoped Ruff
  checks passing on 2026-10-22. No new full-project run or manual website
  assignment/removal test is claimed. These are service-level operations;
  dedicated staff money-action interfaces were not yet connected at that checkpoint.

Also on 2026-10-22, the staff website receipt-registration milestone is implemented:

- Managers and administrators open `Register receipt` from the order's
  Payments panel. An order financial account is required by the underlying
  service; the link is hidden for legacy orders without an account.
- `ManualPaymentReceiptForm` accepts a positive decimal amount, office payment
  or bank transfer and an optional comment. A hidden operation key is generated
  on GET and retained on POST/error; online payment is not offered.
- `ManagerRecordReceiptView` delegates to `record_manual_order_payment()`:
  one `PAID` manual Payment and one account deposit are created atomically.
  No assignment, debt settlement, order-status change or Invoice is created.
- Tests cover manager office receipt, administrator bank receipt without an
  invoice, customer POST denial, same-key retry, conflicting data, invalid
  amount with retained form/key, and list-filter/page context through the
  order link, submission and Back to order link.
- The user reports receipt-view, receipt-service and existing manager-order-view
  modules and scoped Ruff passing. Opening the form and returning to the order
  were manually confirmed. The user also verified actual receipt registration:
  available funds increase by the received amount; debt remains unchanged.
  No new full-suite run is claimed.

As of 2026-10-25, staff website assignment and cancellation are implemented:

- Managers and administrators assign available funds from the order page.
  GET only displays the form; POST delegates to the existing atomic service.
  Before shipment only available funds decrease; after shipment the matching
  obligation is settled as well. No new receipt or invoice is created.
- The order page displays paginated assignment history, its actor, amount,
  comment and cancellation details. Active rows link to cancellation; cancelled
  rows remain visible without a cancellation link.
- Cancellation requires a non-blank reason and a hidden operation key. Before
  shipment it restores available funds; after shipment it restores both funds
  and the corresponding debt, preserving the receipt, shipment and COMPLETED.
  Same-key retries do not credit available funds again; a new-key second
  cancellation shows a form error and retains the original cancellation reason.
- Tests cover manager actions, administrator cancellation after shipment,
  customer POST denial, required reason, retries and retained error-form keys.
  Links, Back to order and hidden next fields preserve the original order-list
  filter/page through GET and POST. The assignment history remains paginated.
- The user reports the assignment/cancellation view modules, assignment selectors,
  existing manager-order views and Ruff passing. All 13 cancellation-view tests
  pass. Manual website checks confirmed assignment balance/debt changes,
  cancellation and retained list filters, including COMPLETED. The subsequent
  full suite passed **846 tests in 1025.223 seconds on 2026-10-25**.
  The user's git diff --check reported no whitespace errors, only LF/CRLF
  warnings. Independent concurrent-request verification remains open.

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

- Receipt input: positive amount, manual office/bank method and caller-supplied
  operation key; comment is optional. Output is a Payment representation with
  201, including safe same-key retries. No Invoice, assignment or debt settlement
  is created. Manual online confirmation is rejected.
- Assignment input: positive amount, operation key and optional comment.
  Output is 201 with id, order_id and a decimal amount string, including retries.
  Available funds/order limits are enforced; before shipment no debt is created.
- Cancellation input: operation key and required non-blank reason. The selected
  assignment is cancelled whole, with 200 and assignment_id/reversal_id.
  A safe retry returns the same reversal. A new-key second cancellation is
  rejected without a second credit or overwritten cancellation reason.
- Authenticated customer POSTs return 403. Field and business-rule failures
  return 400 without partial financial changes. After-shipment cancellation
  reverses both application and assignment, retaining receipt, shipment,
  original source/application rows and COMPLETED.
- These are API/service checks, not a claim of new manual API verification or
  independent concurrent-request coverage. Models and migrations are unchanged.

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

The shipped-unpaid list was committed and published as `c7abdc5`.
Next: improve the order financial summary and collapsible histories as described
below, then finish receipt-correction validation/interfaces and actual cash/bank refunds.
Pre-shipment item editing also remains open.
Existing staff `Finances` account pages display balances/history read-only.
No shipment correction/reopening is added. Independent concurrency coverage
for the new financial workflows remains open.

<a id="order-funds-models"></a>

## Order Funds and Shipment Model Map

Model relationships and website/API/service implementation status as of 2026-11-11.
Keep this section synchronized with the main README and published Russian version.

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
receipt registration and explicit assignment/cancellation forms are connected
to the website and API. Independent concurrency tests remain pending.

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

## Goal and Boundaries

Build the smallest reliable link between an order, confirmed customer funds,
full shipment, and any remaining debt. Preserve the immutable account ledger
and atomic balance services from PHASE 22. The result must be demonstrable
with test data before the minimal 1C integration in PHASE 25 and the
internet-facing test pilot in PHASE 26.

Do not replace the existing `Payment` and invoice workflows in one step.
The model may allow later partial shipments, but a partial-shipment action
and UI are out of scope now. Complex mixed-payment checkout, automatic
selection of orders/amounts to pay, goods-return logistics, and a real payment
provider are deferred. Separate office and bank receipts for one order, pre-shipment
fund assignment, and actual manual cash/bank refunds are in scope. Only
provider-driven online withdrawals/refunds are deferred, not all refunds.
This does not introduce a new post-shipment goods-return workflow.

## Clarification of 2026-10-15: Order Payment and Manual Refunds

- Receipt registration and assigning funds as payment for an order are
  separate actions. `Payment` records a receipt; its `PAID` status alone
  does not mean the order has been paid. Derive order settlement from active
  fund assignments, not just the sum of related receipts.
- Fulfillment and settlement remain independent. Removing payment from a
  shipped order does not change `COMPLETED`. Preserve other assignments
  and the remaining amount when one assignment is removed.
- Both managers and administrators may explicitly assign available funds
  before or after shipment. Before shipment, assigning 100 BYN from an
  available 100 leaves freely available funds at zero and debt at zero.
  Those funds cannot simultaneously be assigned to another order.
- Removing an order payment assignment requires a non-blank comment and
  preserves its reason, actor, time, amount, order link, and append-only
  history. Before shipment, it restores the available 100 and leaves debt
  at zero. The actual receipt and its account credit remain unchanged.
- The removal action is the same whether the employee selected the wrong
  order or later discovered a fictitious receipt. Correct the receipt
  separately after undoing dependent assignments; never restore an entire
  old balance snapshot or modify unrelated receipts.
- Within existing cancellation permissions, cancelling an order releases
  assigned funds for reuse and blocks new assignments. It does not prove
  cash was paid out or a bank refund occurred.
- PHASE 23 includes actual manual office-cash and bank-transfer refunds.
  Staff separately confirm the real payout and record its amount, method,
  reason, actor, time, and funding link. The money-out operation, available
  balance decrease, and history are atomic and idempotent. Do not refund
  more than the funds available for that refund or erase the original receipt.
- Remove active `FAILED` paths rather than using failure as a cancellation
  lock. Check the order's cancelled state to reject new payment assignments.
  Preserve historical data and applied migrations; agree any demonstration
  data cleanup separately.
- Shipment accounts for assigned prepayment exactly once. Assigned 100 with
  zero freely available, followed by shipment of 100, must not deduct 100
  again or leave debt on a fully covered order. An obligation arises only
  at shipment; do not create fictitious debt before it.
- Existing `allocate_customer_funds()` decreases both available funds and
  debt and cannot implement pre-shipment assignment. Existing
  `record_customer_refund()` increases available funds and is not a real
  payout. Define correct public financial operations instead of writing
  balance fields directly.

## Confirmed Business Rules

- Clarified on 2026-10-14: choosing a payment method at checkout is not
  evidence that money has been received. Checkout stores that preference on
  the order but creates no `Payment`, account credit, or customer debt.
  An order awaiting payment does not require a pending receipt record or a
  new fulfillment status.
- An actual office payment creates `Payment` only when an authorized
  manager or administrator records and confirms the received amount.
  Verified bank receipts follow the same rule. In one atomic operation,
  create `Payment` directly in `PAID`, record exactly one account-ledger
  credit, and increase the customer's unallocated available balance.
  Either all changes are saved or none are saved; a retry must not create
  another payment or credit. Debt settlement remains a separate staff action.
- Event boundaries are explicit:

  | Event | Create `Payment`? |
  |---|---|
  | Customer places an order and selects office payment | No |
  | Employee issues an `Invoice` | No: it is a document requesting payment |
  | Employee confirms money actually received in the office | Yes |
  | Employee confirms a verified bank receipt | Yes |
  | Employee assigns already received funds to an order before or after shipment | No: this is a separate financial operation |

  For a 100 BYN order, an actual office receipt of 40 BYN creates one
  `Payment` for 40 BYN. A later bank receipt of 60 BYN creates a second
  `Payment` for 60 BYN. Before the money arrives, there are no payments.
- `CustomerAccount` stores the customer's available prepayment and debt;
  `Invoice` is an optional document requesting payment; `Payment` records an
  actual confirmed receipt. An invoice is not required for every order and
  must be issued from the order without requiring a fictitious payment.
- Order placement and invoicing do not create customer debt. Debt arises only
  after shipment is confirmed, for the shipped value.
- In the current business workflow, `Complete order` means full shipment of
  the order. Since 2026-10-20, website/API completion records the shipment,
  full debt and application of existing prepayment atomically and idempotently
  with `COMPLETED`. An unpaid order may still be `COMPLETED`.
- `OrderStatus.SHIPPED` is declared but currently unused. It is reserved for
  a future delivery flow where goods have been dispatched but not received.
  Receiving that delivery must not create debt a second time.
- Use an explicit shipment identity and an order-item quantity foundation
  so later partial shipments can be represented without multiplying order
  statuses. Do not implement partial shipment in this phase.
- One order may receive several separate `Payment` records, each confirmed
  for the amount actually received and credited exactly once. Full shipment
  remains a single action in this phase. For example, a 120.00 order may
  receive 100.00 first and 20.00 later; neither receipt automatically
  allocates funds to its debt.
- Managers and administrators need a separate website view of outstanding
  shipment debt. Its primary operational view must be a
  list of shipped orders with an unpaid amount, showing the customer,
  shipment, and remaining amount for each order. A customer summary may
  complement this view, but must not replace the order-level list. Limit
  and paginate it; do not load settled shipment history by default.
- Initially, actual payment is accepted only in the office or by bank
  transfer. Selecting a payment method, issuing an invoice, or marking an
  order `COMPLETED` does not prove that money was received. A confirmed
  receipt funds the customer account; a separate explicit staff assignment
  pays the order before shipment or settles its debt afterward.
- Manual receipt recording accepts the actual received amount, rather than
  confirming a pending payment automatically prepared for the order total.
  Do not carry over the old pending-payment buttons without reconsidering
  their meaning. Office and bank receipts use one explicit registration
  step that creates a confirmed receipt, not a `PENDING` draft followed by
  a later transition to `PAID`. Legacy pending and mock records must never
  be treated as received money implicitly.
- Confirming receipt credits available customer funds but never assigns
  them to an order automatically. A manager or administrator selects an
  order and explicit amount, bounded by freely available funds and the
  remaining amount to pay. After shipment, respect that order's remaining
  debt as well. Before shipment, assignment must not create debt.
- After staff explicitly select the order and amount, choose its funding
  sources automatically FIFO within that same account and currency. Use
  only unused portions of non-reversed deposits, including usage by other
  orders. Deposits of 40 and 60 funding an assignment of 70 contribute 40
  and 30; the second deposit retains 30. This source selection is not
  automatic order assignment or automatic debt settlement.
- Cancel only a whole selected assignment in this phase. To correct an
  assignment of 70 to 50, cancel the 70 and create a new assignment of 50.
  Do not edit or delete the original assignment or its source rows. A
  separate linked reversal is the cancellation history; no additional
  cancellation table is required for the pre-shipment service.
- Only assignments whose financial debit has no reversal consume the
  remaining order amount or a deposit's unused portion. Historical sources
  remain traceable but must not keep released money unavailable.
- Customers cannot manually assign or remove order funds. Cancelling their
  own `NEW` order may automatically release its active assignments after
  checking ownership, active user, and current order status. This permission
  does not expose the private release helper through a view or API action.
- The customer must see their own personal and legal accounts separately
  in the website account area: currency, unallocated available funds
  (prepayment), order-assigned prepayment, and outstanding debt without
  double counting. This read-only view must not expose
  another customer's balances or create accounts implicitly.
- Bind each order to one specific `CustomerAccount` when the order is created.
  A personal order uses its owner's personal account; a legal-entity order
  uses that owner's legal account. Payment credits, shipment debt, and
  allocations use the account recorded on the order, not a later inference
  from the user's current profile or role. Reject an account owned by
  another user or of the wrong type; never silently reassign an existing
  order to another account.
- At checkout, require the matching account to exist. If it is missing,
  reject order creation with a clear error and leave the cart, stock, and
  order data unchanged. Do not create or repair an account implicitly during
  checkout; fix the missing registration/profile workflow separately.
- PHASE 23 includes staff editing of order items only in `PROCESSING`, after
  moving the order into processing (agreed 2026-11-18). `NEW` orders must first
  be taken into processing. Editing is allowed before full shipment,
  including when part of the price has already been received. Confirmed
  `Payment` amounts and account credits represent actual receipts and must
  not be rewritten when the order total changes. No order-item editing is
  allowed after shipment is recorded.
- Agreed on 2026-11-20: if an item edit reduces the order total below its
  active assigned prepayment, automatically release exactly the excess to
  the same customer's available balance as part of that edit. For 700 assigned
  and a revised order total of 500, retain 500 assigned and free 200.
  If assignments do not exceed the revised total, release nothing. Preserve
  actual Payment/deposit records and unrelated orders; this is release of
  reserved funds, not a cash/bank payout or automatic settlement of other debt.
  Stock, totals, partial release and linked audit history must commit or roll
  back together. Preserve original financial records and funding-source traceability.
  Implemented for quantity reduction on 2026-11-20: reverse each affected original
  assignment and, where needed, create a smaller replacement from its retained
  source portions. Original assignments and sources remain in history.
  Connected to selected-line removal on 2026-11-22: 960 → 260 frees 700.
  Release uses LIFO, newest assignment first (created_at, pk descending),
  then newest originally used receipt portions within that assignment.
  Retain earlier assignments/source portions and do not assign unrelated free funds.
  Example: assignments 400 then 300, revised total 500 → release 200 from the
  last 300, retaining the original 400 and 100 of the later assignment.
- Agreed on 2026-11-20: do not remove the last order line. Rejecting the entire
  order uses order cancellation. The guard and selected-line removal are
  implemented and scoped-tested as of 2026-11-22.
  Website rule confirmed on 2026-11-23: reduction has a minimum quantity of 1;
  removal is a separate action governed by the total number of order lines.
  Either of two single-unit lines may be removed; the last line must remain.
- The manager coordinates a proposed edit with the customer outside the
  website, using an available communication channel, before saving it.
  Saving the edit means the manager takes responsibility for that agreement.
  Do not add an online customer-approval step, pending-change state, or
  approval workflow in PHASE 23. If the customer disagrees, existing
  pre-shipment cancellation rules apply; a new order can then be placed.
- If an invoice was issued, the manager must explicitly cancel it before
  editing the order and issue a new invoice for the revised total afterward.
  Never silently change an issued invoice. Updating order items must also
  keep the order total and stock reservations consistent.
- An additional quantity of a product is a new order item with the current
  validated selling-price snapshot and its own stock reservations, even if
  the product already appears in the order. Existing item prices, quantities,
  and reservations are not silently extended or repriced. Separate price
  batches of the same product remain visible as separate lines.
- Batch addition uses one shared comment for the whole set. The employee stages
  several products/quantities, enters the reason once and confirms one operation.
  The reason is optional during preparation and required at confirmation.
  Each saved line gets a separate history entry with the shared reason and actor.
  Selection/search/removal does not write order lines, stock or history.
  Confirming the batch is atomic; any failing line rolls back the entire set.
- Before the manager adds a new order line, recalculate the customer-facing
  selling price from current supplier pricing using the project's pricing
  rules, show the result, and require explicit confirmation. Do not accept
  the new line at a stale catalog price. If the confirmed price changes
  before saving, require confirmation again; existing lines stay unchanged.
- To reduce or remove a quantity, the manager explicitly selects the order
  line/price batch to change. The system must not choose between older and
  newer price batches automatically. Recalculate the total and adjust only
  the selected line's reservations, without repricing the other lines.
- Within the selected line, release stock reservations in the reverse order
  of their original allocation: supplier stock before own warehouse stock.
  For a line reserved as four own-stock units and three supplier units,
  reducing quantity by two releases two supplier units.
- Every manager edit to order items requires a non-blank reason. Record a
  separate append-only order-change history entry for each successful edit:
  who made it, when, why, which item/price batch was added, reduced, or
  removed, the before/after quantity and price snapshot, and the before/after
  order total. Preserve enough detail to explain the reservation change.
  A rejected or rolled-back edit must leave neither a history entry nor a
  partial change to the order total or stock reservations.
- The customer-facing order page shows the updated items, quantities, prices,
  and total, with a visible indication that the order was changed. The
  manager's reason and internal order-change history are available only to
  managers and administrators; never expose them in the customer UI or API.
- An issued invoice records the full order total at issue time.
  Partial receipts are separate Payment records and do not rewrite
  the invoice amount.
- Both managers and administrators may issue and cancel invoices. An issued
  invoice blocks another issue for that order until explicitly cancelled.
  Cancellation preserves the document, number, required reason, actor,
  and time; a replacement has its own number. Keep at most one `ISSUED`
  invoice per order, enforced by the database. Invoice creation and
  cancellation do not record receipt or settle an order.
- A payment may reference the invoice it was made against.
  Office receipts may have no invoice. Existing payment-to-invoice
  references survive invoice cancellation or replacement.

## Business Flow to Model

1. After actual office payment or verified bank receipt, an authorized
   employee enters the received amount and confirms receipt registration.
   In one atomic operation, create `Payment` directly in `PAID` and one
   idempotent account credit, updating the available balance. This increases
   available funds only; no debt is settled yet. It may happen before or
   after shipment. No pre-existing pending payment is required.
2. A manager or administrator explicitly assigns funds to a selected order.
   Before shipment, freely available funds decrease by the assigned amount,
   but debt remains zero. Record the funding source, order, and amount to
   prevent double use. After shipment, assignment settles that order's debt.
   Do not use the existing debt-allocation operation before shipment.
3. The `Complete order` action records the full shipment and its obligation
   in the correct personal or legal customer account, then moves the order
   to `COMPLETED`. Account for already assigned prepayment exactly once,
   without deducting freely available funds again. The uncovered amount
   becomes outstanding debt; without assignments, the full amount is owed.
   Do not automatically select free funds for a new assignment. A retry
   must not duplicate shipment, obligation, or application of prepayment.
   Before this action, a manager may revise the order items and total;
   previously received funds remain unchanged. An issued invoice must be
   cancelled before the edit and replaced afterward.
   Later explicit assignment of available funds settles the remaining
   obligation, bounded by both available funds and that order's debt.
   Partially paid shipped orders remain in the staff unpaid-orders list
   with their remaining amount; fully settled orders leave that list.
4. Removing an order payment assignment releases its funds and recalculates
   settlement using the remaining assignments. After shipment, restore the
   corresponding debt while keeping `COMPLETED`; before shipment, debt
   stays zero. Preserve the real `Payment` and credit. A non-blank comment
   and append-only audit history are required.
5. To correct an incorrectly recorded receipt, first undo every assignment
   depending on that funding, then reverse its account credit. Decide the
   resulting receipt status and correction UI separately: the old return
   to `PENDING` is not automatically appropriate for the new meaning of
   `Payment`. Preserve an auditable trail and roll back a failed correction
   instead of leaving mismatched states.
6. Cancelling an order releases its assigned funds to the available balance,
   blocks new assignments, and does not pay money out automatically.
   Existing restrictions on post-shipment cancellation remain in force.
7. An actual cash payout or bank refund is recorded separately by staff.
   Decrease available funds by its amount and retain the real payout and
   audit history without duplicates. This manual refund is required now;
   provider-driven online withdrawal integration is deferred.

Example without pre-shipment assignment: a confirmed receipt of 100.00 adds
100.00 available funds; shipment of an 80.00 order adds 80.00 debt.
Until a manager allocates funds, both
balances remain visible. Allocating 50.00 leaves 50.00 available and 30.00
debt. These are separate steps even when payment precedes shipment.

For a 120.00 shipped order, two confirmed receipts of 100.00 and 20.00
create two funding records. The manager may allocate 100.00 first, leaving
20.00 order debt, and later allocate the remaining 20.00. The shipment is
still recorded only once.

Pre-shipment assignment example: receipt of 100.00 creates available funds
of 100.00. Assigning all 100.00 to the order leaves freely available funds
at zero and debt at zero. Shipment of 100.00 accounts for that assignment
once and leaves no unpaid debt; it must not deduct another 100.00.

Manual refund example: after assigning the received 100.00 before shipment,
cancelling the order restores available funds to 100.00 but does not pay the
customer. A separately confirmed cash or bank refund of 100.00 then leaves
available funds at zero, preserving both the original receipt and refund.

An order initially totaling 100.00 may receive an unassigned 60.00 before
shipment. If the manager changes its items and total to 120.00 before
shipment, the
confirmed 60.00 stays as available funds and debt stays zero. Full shipment
then creates 120.00 debt; allocating 60.00 leaves 60.00 debt. No old payment
amount or issued invoice is silently rewritten.

If an order already contains seven units of one product at 100.00 each,
reserved as four from own stock and three from a supplier, adding five more
after the selling price changes to 130.00 creates a second order item at
130.00 with its own current-source reservations. The first seven stay at
100.00. The item total is 7 × 100.00 + 5 × 130.00 = 1,350.00 before any
separately charged delivery. Do not assume a changed supplier purchase price
has already refreshed the customer-facing catalog price: validate the price
used for the new line before accepting the edit.

The links explain *why* a balance changed. Account balances alone do not
identify the source of funds or the order being settled.

## Agreed Receipt-Correction Rule — 2026-11-09

The basic `cancel_manual_order_payment()` service is implemented. The user reports
all 12 correction-service tests, the existing receipt-registration module, scoped
Ruff and diff checks passing. Covered cases include unassigned receipt cancellation,
Payment history/reason, active-assignment rejection and cancellation after release,
same-key retries, changed-reason/new-key conflicts, customer/inactive-manager denial,
administrator bank-receipt correction and atomic rollback on history-creation failure.
At that initial checkpoint, website/API cancellation was not connected, and
payment/credit consistency, post-shipment preservation and independent concurrency
checks remained open. Updated service/website results appear in the current plan.
At that correction-service checkpoint,
the latest full regression was 920 tests; the later account-funding checkpoint
is recorded in the current work plan below.

- A manager or administrator may cancel an erroneously registered manual receipt
  with a required reason. Its original `Payment` changes from `PAID` to
  `CANCELLED`; it is not reset to `PENDING`.
- Reverse the linked deposit through an additional financial operation.
  Keep the original receipt and credit, the reversal link, reason, actor and time.
  The financial reversal and Payment status/history update must be atomic.
- First case: 100 BYN was recorded but never received, and no funds were assigned.
  Cancelling the receipt subtracts 100 BYN from available funds without changing debt
  or fulfillment status. This correction is not a cash or bank payout.
- Dependent assignments must be safely undone before cancelling their source
  receipt. Keep their history and any required debt restoration; do not reopen shipment.
- A later valid receipt is a new `Payment`. Preserve legacy `PENDING`/mock
  workflows without fictitious account credits; the existing
  `reset_payment_to_pending()` guard for deposit-linked receipts remains in place.
- Implement the service incrementally through TDD, starting with cancellation
  of an unassigned receipt. Verify history, required reason, authorization,
  dependencies, retry safety, rollback and concurrency in subsequent steps.

## Order Financial UI — In Progress

The user requested this UI improvement before continuing receipt-correction work.

Progress on 2026-11-10: available account funds are shown in the shipped-unpaid list.
Staff order detail has a financial summary, separate action rows and collapsed
receipt, assignment and invoice histories. The user confirmed the order/invoice
view modules and manual UI checks after template repairs. Receipt pagination
(20 + 1 entries), page-independent receipt totals and links retaining return/other
history parameters passed focused tests. Keeping histories expanded after page
changes remains unfinished. No new full regression or UI Ruff result is claimed.

- In `Unpaid shipped orders`, show the customer account's available funds for
  assignment in green. A receipt of 150 and assignment of 90 leaves 60 if there
  are no other account movements. This is the shared account balance, not an
  order-specific receipt-minus-assignment calculation. Reuse the account already
  loaded with each shipment; do not fetch transaction history per row.
- On staff order detail, place a compact financial summary before the receipt
  and assignment action buttons: active confirmed receipts registered through
  this order, active funds assigned to it, its shipment debt and the customer
  account's funds available to assign. Order debt starts at shipment, not checkout.
  Exclude cancelled/reversed records and derive totals independently of history pages.
- Start receipt and assignment histories collapsed; expanding each shows its list.
  Keep assignment pagination and add receipt pagination, 20 entries per page.
  Collapsing content alone does not limit the database selection.
- Preserve list filters, Back links and independent history page parameters.
  Opening a history page through pagination must keep that history visible.
- Implement through the agreed teaching/TDD workflow. Application/template
  changes and test/Ruff runs remain manual user work.
- Next prioritize account receipts without orders as agreed below. Then finish
  history expansion on page changes and resume receipt-to-credit consistency,
  post-shipment tests, cancellation interfaces, real payouts and concurrency.
  This UI request does not change receipt/assignment/shipment financial rules.

## Account Receipts Without Orders — Agreed 2026-11-10

This is required in PHASE 23. The model step is complete:
`Payment.order` is nullable and the `payment_requires_order_or_deposit`
database constraint rejects a record with neither reference. Migrations
`0012_allow_payment_without_order` and `0013_require_payment_order_or_deposit`
exist. The user confirmed **14 payment/history model tests** in **11.231 seconds**,
scoped Ruff and `makemigrations --check --dry-run`. Both new cases and existing
order-linked payments pass. The user confirmed the website database migration
check on 2026-11-11; the full checkpoint run passed 1002 tests in 1215.051 seconds.
The subsequent checkpoint passed **86 related tests in 138.452 seconds**:
receipt/correction services, the financial summary, manager order/unpaid-list views
and invoice views. Ruff for orders/payments passed; git diff --check reported only
LF/CRLF warnings. This was a scoped checkpoint, not a new full-suite run.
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

A customer may have a financial account and pay before placing any order.

- From `Finances → Customer accounts → account`, a manager or administrator
  records actually received office cash or bank-transfer money. Create one
  confirmed `Payment` and its linked deposit atomically; increase available
  funds only. No order, Invoice, assignment or debt is created automatically.
- Make the order link optional for such a receipt while keeping the account
  identifiable through `Payment.deposit_transaction.account`. An orderless
  Payment must have a linked financial receipt; reject records with neither
  an order nor a deposit. Existing order receipts remain supported.
- The optional order is registration context. Later assignment uses the
  existing assignment/source/application links; do not attach a previously
  orderless receipt to one order or confuse the receipt with settlement.
- Before exposing the action, adapt payment lists/details, customer ownership
  checks, API output and legacy invoice paths for `order=None`. Account-linked
  receipts must stay visible to their owner/staff; order-dependent actions
  need an actual order. Preserve legacy pending/mock flows without fictitious
  credits. Keep amount/currency/account checks, permissions, retry safety and
  atomic history/correction rules.
- Account detail shows customer information and three agreed figures:
  **freely available funds**, **prepayment assigned before shipment**, and
  **debt from shipped orders**. Use these explicit labels instead of an
  ambiguous debit figure. Assigned prepayment excludes applied/reversed amounts.
- Place `Register receipt` beside the account summary. Keep transactions
  initially collapsed with their existing 20-entry pagination inside; preserve
  account-search filters, return links, independent history pages and expansion
  when paging. The same customer may have separate personal and legal accounts.
- Start through TDD with a linked receipt for a customer with zero orders,
  then reject an orphan Payment, implement the account service and adapt its
  consumers before the staff form. Application code/migrations/checks remain
  user work; documentation is maintained by the assistant.
- After this block, return to the unfinished order-history expansion behavior,
  receipt-to-credit consistency/post-shipment checks, cancellation interfaces,
  real manual payouts and concurrency. Update implemented model diagrams in
  both READMEs/plans when the schema change has actually been made.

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
is manually verified; 454 related tests passed. Next: pre-shipment order item edits.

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

## Staff order-item change history — 2026-11-25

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
The website customer indicator and all three item-editing APIs are complete.

Validation: one selector test and five history-view tests passed individually.
The user then confirmed a related run of test_order_item_change_selectors,
test_order_item_change_views, test_manager_views, test_order_item_addition_views,
test_order_item_quantity_views, test_order_item_removal_views and
test_order_detail_views. No new full-suite count or duration was reported.

<a id="customer-order-change-indicator"></a>

## Customer order-change indicator — 2026-11-25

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
Models, migrations and relationship diagrams are unchanged. Quantity-reduction and removal APIs are implemented below.

<a id="order-item-quantity-api"></a>
<a id="order-item-removal-api"></a>

## Quantity-reduction and item-removal APIs — 2026-11-25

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

## Batch-addition API — 2026-11-26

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

## Archived Design Questions and Further Extensions

This section preserves questions from earlier checkpoints. The accepted PHASE 23
scope and its verified result are recorded in the [final checkpoint](#phase-23-final-checkpoint).

- Receipt registration already uses a stable `operation_key` and linked
  account credit. What additional evidence of office payment or bank
  receipt should be stored when connecting the staff interface?
- Preserve the implemented prepayment application and post-shipment
  assignment/removal when connecting staff interfaces and receipt correction.
  Available 100 -> assign 100 before shipment -> zero available/zero debt ->
  release back to 100 remains valid. Do not substitute debt allocation or
  receipt totals for assignments or deduct prepayment twice.
- The manual payout service and LIFO sources are connected to website/API
  actions under the step 7 rules. Preserve required reasons, actor and retry key;
  use `record_customer_payout()`, not positive-delta `record_customer_refund()`.
- New invoices and PDFs use independent `InvoiceItem` snapshots. On 2026-11-18
  the user confirmed applying 0018 to the development database and manually
  verifying a new invoice PDF; legacy demonstration invoice backfill is excluded.
- Separately verify concurrent invoice issuance and number allocation.
  The one-issued-invoice constraint does not solve all numbering races.
- Decide how to prepare old demonstration orders without an account for
  future financial scenarios and when to make the relation mandatory in
  the database. They currently retain an empty transitional relation;
  new checkouts reject a missing account without implicit assignment.
- Which item, price, tax, and delivery snapshots form the full shipment
  amount? How will the model permit partial quantities later?
- Use `OrderFundAssignmentSource` to find active assignments dependent on a
  receipt before correcting it. Define the correction's atomic boundary,
  receipt status, and dependency guards, including post-shipment effects.
  Source traceability alone does not implement safe receipt correction.
- Add independent concurrency coverage for assignment, release, and order
  cancellation on a shared account. Account locks and sequential service
  tests are not a substitute for verifying concurrent financial workflows.
- Resolved on 2026-10-19: no shipment correction/reopening in PHASE 23.
  Add explicit confirmation before `Complete order`; preserve one shipment
  per order. Money corrections and future goods returns are distinct workflows.
- Quantity reduction, removal and addition services with history are implemented.
  All 42 history/editing tests are included in the 130-test related regression
  that passed in 89.038 seconds on 2026-11-22; scoped Ruff and diff checks passed.
  Quantity reduction/removal now use inline staff forms, verified on 2026-11-23.
  Account money forms, errors and navigation passed all 62 related tests in
  86.084 seconds on 2026-11-24, with finance/payments Ruff and whitespace checks.
  Batch addition with one shared reason is implemented and manually verified.
  The latest related run passed 111 tests in 153.416 seconds; the full run passed
  1200 tests in 1262.037 seconds on 2026-11-24. Project-wide Ruff,
  model/migration consistency and whitespace checks passed.
  Batch addition is committed as `835daed`. Staff history display passed its
  selector/view checks and seven related modules on 2026-11-25, with orders Ruff,
  whitespace and manual display/collapse checks. The website customer indicator
  passed its seven tests and the combined 36-test run in 34.759 seconds on
  2026-11-25; orders Ruff, whitespace and manual display checks passed.
  The quantity-reduction API passed eight targeted tests and 88 related tests,
  api/orders and orders Ruff, and whitespace checks on 2026-11-25.
  Item-removal API is also complete: 16 combined targeted tests and 96 related
  tests, api/orders and orders Ruff and whitespace checks passed on 2026-11-25.
  Batch API is complete: 29 targeted API tests, 109 related tests in 89.852 seconds
  and the full 1242-test run in 1057.890 seconds passed on 2026-11-26.
  Other combinations with order cancellation, receipts,
  payouts and invoice snapshots, plus retries/concurrency, remain open.
  Never silently rewrite recorded shipments or original financial history.
- How should the order-level debt list present multiple shipments or
  payments when these are introduced later? Keep personal and legal account
  balances visibly separate. An optional customer summary must drill down
  to individual unpaid shipped orders.

Record the chosen rules with numerical examples and expected account deltas
before writing migrations.

<a id="current-work-order"></a>

## Incremental TDD Work Plan

The numbered work order retains the implementation history.
The verified result is recorded in the [final checkpoint](#phase-23-final-checkpoint).
Full shipment, debt creation, fund assignment/removal,
customer balances and the staff shipped-unpaid list are implemented.
Receipt correction is connected to the service, website and API; 18 service,
13 website and 11 API tests pass. Order financial UI is complete: histories retain
expansion when paging, and payment/order return links retain context.

Current point: the user committed the model checkpoint.
`record_manual_account_payment` is implemented with 17 passing tests and Ruff;
related receipt/correction modules passed during refactoring.
Step 3 is complete: page/API support and account-receipt POST pass related checks.
Invoice rejection without an order is covered and the own-history API test is restored;
receipt service (18 tests), client API (7 tests), Invoice modules and Ruff pass.
Step 4 is implemented: staff account summary, orderless receipt form, safe
search/account return context, amount validation, retries, customer denial and
collapsed transaction paging. The user confirmed focused tests, related modules,
Ruff, manual navigation/history checks and the website migration check.
The account-funding checkpoint is committed. Step 5 (order financial UI) is complete:
99 related tests, 6 summary-selector tests, Ruff and git diff --check passed.
Step 6 is implemented across service, website and API. The user confirmed
29 tests in 38.584 seconds (18 service, 11 website), then 11 API tests in
9.371 seconds on 2026-11-12. Receipt-author display was then added to payment
detail/order history; 49 related tests in 79.340 seconds, Ruff and diff pass.
Current website correction module: 13 tests. The full regression passed;
before committing, check the staged diff and visually confirm the author labels.
Then proceed to step 7; independent concurrency checks remain in step 9.
Full checkpoint validation passed on 2026-11-12: 1047 tests in 938.154 seconds,
project-wide Ruff and git diff --check (LF/CRLF warnings only).

1. **Payment model protection — complete.** Records with neither an order nor
   a linked deposit are rejected; existing order-linked payments remain valid.
   Both new cases and related models pass: 14 tests, Ruff and the migration check.
   Diagrams/documentation are current. First checkpoint: logical intermediate
   commits of the accumulated validated work.
2. **Direct account receipt — service implemented.** The customer may have no
   orders; office/bank receipts atomically create a PAID Payment and one credit.
   Only available funds increase. Roles, separate accounts, amount/currency,
   keys/retries, conflicts and rollback pass 17 tests and Ruff. Validation and
   Payment creation are shared with receipt registration through an order.
3. **Consumer/API adaptation — complete.** Payment lists/details, email search,
   account identification, client ownership and staff receipt POST pass checks.
   Order links/Invoice cards are conditional. Legacy validators reject Invoice
   creation without an order; the separate own-history API test is restored.
   Related service/API/Invoice modules and Ruff pass.
4. **Staff account page — implemented; checkpoint committed.** Customer details and
   three balances, Register receipt and the office/bank form are connected.
   Account/search/filter context survives Back and successful POST. External
   returns are rejected, repeated submissions do not double-credit funds,
   customer GET/POST is forbidden, and amount precision matches Payment.
   Transactions start collapsed, keep 20-entry pagination inside and remain
   expanded when paging. Focused/related tests, Ruff, manual UI checks and the
   website migration check are confirmed. The account-funding checkpoint was
   committed by the user. An actual orderless receipt increases only available
   funds; it does not create an order, assignment or debt.
5. **Order financial UI — complete.** Receipts, assignments and invoices retain
   expansion on their own page changes and keep other history/list parameters.
   Open payment and Back retain the order history context; only the linked order
   is accepted. Existing 20-entry pagination remains. Summary boundaries cover
   other orders/debt on the shared account, cancelled assignments, no shipment
   and full settlement. Confirmed: 99 related tests in 123.751 seconds, 6 summary
   tests, Ruff and git diff --check. No subsequent full-suite run is claimed.
6. **Receipt correction — service, website and API implemented.** Amount,
   currency and order-account consistency, orderless/post-shipment cases,
   explicit dependency release and COMPLETED/debt preservation pass 18 service
   tests. The form, reason, errors, safe return context, roles, retries and
   legacy exclusion and authorship pass 13 website tests. Account links to paid manual receipts
   through an exact account-ID filter. The shared-service API passes 11 tests
   covering 200/400/401/403/404, required fields, roles, retries/conflicts and
   financial/history effects. Registered by and Changed by retain distinct
   staff usernames in payment detail/order history; 49 related tests, Ruff
   and diff pass. Full regression: 1047 tests in 938.154 seconds on 2026-11-12;
   project-wide Ruff and diff pass. Before committing: visual author checks
   and staged-diff review.
   Actual payout is separate;
   independent concurrency verification remains in step 9.
7. **Actual office/bank payouts and website route unification: implemented.**
   Record a separate outgoing movement from
   available funds with reason, actor, history, limits and retry safety.
   Agreed on 2026-11-12: partial payouts from available funds are allowed;
   the amount is positive and cannot exceed the available balance. A payout
   is forbidden while the account being paid out has shipment debt. Staff must
   first explicitly assign funds to settle that debt; payouts do not automatically
   settle it. Example: available 100, debt 60 → assign 60 → available 40, debt 0;
   then a payout up to 40 is allowed. Managers and administrators may both
   confirm actual payouts; retain the confirming user and show their username.
   Cash and bank transfer are both available payout methods; staff select the
   actual method independently of the original receipt method. Keep the original
   receipt method unchanged and record the actual payout method separately.
   Payout funding uses LIFO: consume the newest deposit's free portion first,
   then older deposits as needed, ordered by created_at and primary key descending.
   Order assignments retain FIFO. Exclude reversed deposits and portions already
   assigned or paid out. Prior payouts also reduce sources available for new
   assignments. A receipt used for an actual payout cannot be cancelled as
   erroneous. Models/service and website flow are implemented; migrations are
   applied to the website database. Website submission and return context passed
   tests; success and debt refusal were checked manually. Account history and
   Payments show the author's username. The combined list uses database union,
   shared chronological pagination (20), search-first loading and the existing
   filters. Mixed pagination and the initially hidden history are verified.
   Payment and CustomerPayout remain separate models; kind identifies result
   rows, while the redundant kind search argument/control and tests are removed.
   Journal status clarification: Paid for confirmed receipts, Returned for
   completed payouts, Cancelled for cancelled receipts. Returned is projected
   from CustomerPayout without a new stored status field. Exclude Pending
   entries/options from this working journal; retain model/service support
   used by the existing mock-provider and legacy payment flows.
   Checkpoint 2026-11-17: all 73 related tests, scoped Ruff and whitespace checks
   passed. The prior run (73 tests in 77.754 seconds, 9 failures) is resolved:
   legacy assertions now use (kind, entry_id), and journal scenarios use Paid
   fixtures without changing the Pending setup needed by legacy action tests.
   Method/reference captions are aligned. Full-project regression passed on
   2026-11-17: 1107 tests in 1293.752 seconds; project-wide Ruff passed.
   Website checkpoint e2bfbb4 is published on dev. Payout API is implemented via
   record_manual_account_payout at POST /api/payments/manage/accounts/{account_id}/payouts/.
   Checkpoint 2026-11-18: all 120 payment API tests passed in 150.844 seconds,
   including 13 payout tests; scoped Ruff and whitespace checks passed.
   Covered: manager/admin success, actor/reason, client/anonymous refusal,
   operation-key validation, debt/balance refusals, identical retry and changed-
   amount conflict without new debits, missing account (404), invalid amount
   (including precision/overflow boundaries) and unsupported method (400).
   The response includes Returned and author. Existing payment/receipt/invoice
   APIs are included in this regression; it is not a new full-project run.
   Website route unification is complete; invoice snapshot implementation is recorded in step 8.
   Preserve permissions, reason/actor, operation key, LIFO sources and replay safety.
   At that checkpoint the full-project run was 1107; PHASE 23 remains in progress.
   The route unification agreed on 2026-11-16 is implemented and verified
   on 2026-11-18: payment website routes use `/shop/payments/`, preserving the
   `payments` namespace and `/api/payments/`. Existing mock-payment and related
   website/API tests, scoped Ruff, Django checks and whitespace checks passed.
   The user manually verified journal access and retained account/order return filters.
   Assignment removal or correction of fictitious credit is not actual payout.
   Office/bank refunds belong in PHASE 23; online withdrawal remains deferred.
8. **Invoice snapshots and pre-shipment item edits.** New invoices and PDFs
   use independent InvoiceItem snapshots. Service/PDF regression and individual
   reissue/rollback checks passed on 2026-11-18. Legacy demonstration invoice
   backfill was explicitly excluded on that date. The user applied 0018 to the
   development database and manually verified a new invoice PDF on 2026-11-18.
   All 454 related tests passed in 425.268 seconds, project-wide Ruff and
   whitespace checks passed. Quantity reduction/removal/addition and history
   now have 42 tests. On 2026-11-22 all 130 related tests passed in 89.038 seconds,
   with scoped Ruff and diff checks. Addition recalculates supplier/customer
   pricing, checks confirmation and keeps batches/funds separate.
   Retained-assignment cancellation and edited-order shipment with repeat
   completion are verified. Inline quantity/removal and Payment actions forms
   are implemented, including error redisplay with preserved input and keys.
   All 79 related website tests passed in 88.412 seconds on 2026-11-23;
   orders/payments Ruff and whitespace checks passed. Item forms were also
   manually verified. Migration 0023 is applied in web. Shipment confirmation
   sits below Order actions and blocks page interaction until confirmation or
   Cancel/Esc. Esc leaves the order in PROCESSING. The next run passed 36 staff
   order-page tests in 77.028 seconds, file-scoped Ruff, whitespace and manual checks.
   Quantity/removal buttons remain visible with an issued invoice and expand
   a cancellation notice. Editing forms become available after cancellation.
   The latest run passed 53 tests in 81.790 seconds, orders Ruff, whitespace
   and manual checks.
   Account money forms, error responses and navigation are complete:
   62 tests passed in 86.084 seconds on 2026-11-24, with finance/payments Ruff
   and whitespace checks. The full suite then passed on 2026-11-24:
   1182 tests in 1062.406 seconds, project-wide Ruff, model/migration and
   whitespace checks. The checkpoint includes order-editing services, history
   and migration 0023. Batch addition is now implemented: one shared reason,
   current customer prices/stock, retained formset state and whole-batch rollback.
   The subsequent related run passed 111 tests in 153.416 seconds; the latest
   full run passed 1200 tests in 1262.037 seconds on 2026-11-24, with project-wide
   Ruff, model/migration consistency and whitespace checks.
   Batch addition is committed as `835daed`. Staff history display is complete:
   selector/view tests and seven related modules, orders Ruff, whitespace and
   manual display/collapse checks passed on 2026-11-25.
   The website customer indicator is complete: seven targeted tests and the
   combined 36-test run in 34.759 seconds passed on 2026-11-25, with orders Ruff,
   whitespace and manual checks. Quantity reduction through API passed eight
   targeted tests and 88 related tests, api/orders and orders Ruff, and whitespace
   checks on 2026-11-25. Removal API is also complete: 16 combined targeted tests
   and 96 related tests, api/orders and orders Ruff and whitespace checks passed.
   Batch API then passed 13 targeted scenarios (29 editing API tests overall),
   109 related tests in 89.852 seconds and the full 1242-test run in 1057.890
   seconds on 2026-11-26. Project-wide Ruff, migration consistency and whitespace
   checks passed. Commit this checkpoint, then continue the closure tasks.
   New quantity at a new price is a separate line; update
   totals/reservations atomically. Explicitly cancel an issued invoice before
   editing; reject post-shipment edits. No partial-shipment interface or reversal
   of confirmed shipment is added.
9. **Close PHASE 23.** Legacy-payment cleanup is implemented and checked on
   2026-12-02: mock demonstration and manual status-change/reset services and
   website/API actions removed; active statuses PAID/CANCELLED, default PAID,
   active provider MANUAL only. Migration 0019 is created; financial history is
   preserved. Real online payments remain a future financial-core integration.
   See [cleanup results](#legacy-payment-cleanup).
   Account-to-customer-orders navigation is complete as of 2026-12-01:
   exact customer filter, All, Apply/Reset, pagination and return with the
   account-search context. The invoice count is customer-scoped; 52 related
   tests, finance/orders Ruff, whitespace and manual checks passed.
   See [details](#account-customer-orders-navigation).
   The agreed 8 concurrent financial/invoice scenarios passed on 2026-12-03.
   Current-database reconciliation and the manual money scenario reported
   Issues: 0. Direct order/account round-trip navigation is checked.
   Final full regression passed: 1214 tests in 1284.832 seconds, together with
   project-wide Ruff, migration consistency and whitespace checks. Both-language
   documentation is synchronized; final commit and publication remain.
   By user decision, 1C contract preparation moves to PHASE 25 until access to
   the existing database is available. The first exchange imports in-stock
   products and prices from 1C. PHASE 26 remains a controlled internet pilot
   without real sales or live external payments.

For new business logic or a found defect: explain → targeted test → user result →
minimal implementation → repeat. For existing behavior, prepare a compact set of
missing scenarios and run the completed block together; group suitable variants
with subTest. Reuse shared fixtures/helpers and do not duplicate established checks.
A full run belongs at a substantial checkpoint. Application code, migrations,
tests, Ruff and Git remain user-run; the assistant reads, explains and maintains
agreed documentation. Record the current point before switching work.

<a id="legacy-payment-cleanup"></a>

### Legacy payment cleanup — decision on 2026-12-01

The user confirmed that the old mock demonstration is no longer needed.
It changes Payment status without crediting the account; website/API checkout
already rejects online payments. Actual receipts use record_manual_account_payment/
record_manual_order_payment and a linked financial transaction.

Order: remove mock views, routes, URL service, template and their tests;
then remove legacy manual actions/services; after clearing dependencies, retire
Pending/default and old test assumptions and prepare any required migrations.
Preserve historical records and financial traceability.
Real online payments will be designed separately through the financial core.

Mock views/routes/URL service and their tests have been removed, followed by
legacy manual website/API actions. User checks passed on 2026-12-01: 3 checkout/
PDF scenarios in 3.310 seconds; 51 order/payment-view tests in 261.256 seconds;
3 targeted financial API scenarios in 13.397 seconds.
The legacy services/payment.py module, its exports and tests have been removed;
no create_payment_for_order/mark_payment_paid/mark_payment_cancelled/
reset_payment_to_pending callers remain. Client history and journal fixtures use
test helpers; old pending/mock values are retained as historical data.
The guard test for the removed reset was retired. Client API history passed in
2.105 seconds; then **27 related tests passed in 40.829 seconds on 2026-12-01**:
18 money-movement selector tests, 8 receipt-service tests and 1 API-history test.

On 2026-12-02, Pending was removed from active PaymentStatus and Payment.status
now defaults to PAID. The history helper retains old pending as a string value.
The user confirmed 9 model/API-history tests in 3.734 seconds, followed by
**134 affected-module tests in 128.425 seconds**. Invoice/view fixtures use PAID;
selectors distinguish CANCELLED/PAID. Historical snapshots and read checks retain
the old pending/mock values.

MOCK is removed from active PaymentProvider; MANUAL is the sole active provider.
The journal retains the raw mock value as an archive filter, labelled
Mock provider (archive). Unused validate_client_can_pay_online and its obsolete
tests/fixtures are removed. Payment details label old non-active statuses as
Historical; the obsolete pending-online notice is removed from customer orders.
PaymentMethod.ONLINE remains a future option in the model; checkout still rejects
unavailable online payments. Delivery/method compatibility is checked separately.

The money-movement selector module passed 18 tests; the remaining compatibility
validator passed **4 tests in 0.000 seconds**. The final page/back-context checks
passed **5 tests in 7.620 seconds**.

Migration **0019_retire_legacy_payment_workflow** depends on payments.0018 and
contains four AlterField operations: Payment.provider/status and
PaymentHistory.old_status/new_status. It changes choices/default without a data
rewrite or relationship change. Creation and model/migration consistency are
confirmed. On 2026-12-02 the user confirmed the website database had no outstanding
payment migrations (No migrations to apply).

The full run on 2026-12-02 checked **1204 tests in 3631.360 seconds**:
1203 passed and test_manager_order_filter_defaults_to_active failed because it
prohibited the now-supported All option. The corrected test checks Active
selected by default and All available but unselected. The targeted test passed,
then **25 pagination/customer-navigation tests passed in 28.639 seconds**.
Project-wide Ruff, makemigrations --check --dry-run (No changes detected) and
git diff --check passed; only LF/CRLF warnings remain. The full suite was not
rerun after this test-only fix. The reduced count reflects removal of tests for
obsolete workflows. Cleanup is committed as 63fa377 and published on dev.
The subsequent concurrency block is described below; no unfinished RED remains.

<a id="financial-concurrency-checkpoint"></a>

### Financial and invoice concurrency — 2026-12-03

Eight new scenarios use TransactionTestCase, separate thread connections and a
shared start barrier. The user confirmed the six order scenarios together and
scoped Ruff, then both invoice scenarios with the existing invoice-service modules
and scoped Ruff. Durations of the successful runs were not supplied.

- Competing assignments cannot spend the same available funds.
- Concurrent duplicate requests return one assignment and debit once.
- Assignment and payout compete for the same balance; only one can spend it.
- Repeated concurrent completion creates one shipment, debt and prepayment application.
- Completion with assignment cancellation preserves the final available balance,
  full debt and reversal history, whichever action runs first.
- Completion with an additional assignment settles the shipment once, whichever
  action runs first.
- One order receives one issued invoice and a business refusal for the second request.
- Different orders receive invoices with distinct numbers.

The initial two invoice tests failed in 7.850 seconds with duplicate invoice
numbers. Invoice issuance now re-reads and locks Order, revalidates current data,
checks for an issued invoice, and locks the shared CompanySettings row before
calculating the number. Both locks remain held through document/item persistence.
This serializes invoice creation for the current single-company configuration.
The number format and count-based calculation are retained; the standalone
generate_invoice_number helper does not reserve a number. Actual issuance uses
the protected snapshot service for both order/payment entry points.
No model links or migrations change.

<a id="financial-e2e-and-navigation-checkpoint"></a>

### Reconciliation, manual workflow and account navigation — 2026-12-03

The user reported Issues: 0 from the read-only current-database diagnostic,
then repeated that result after the main manual website workflow. It compares
cached available/debt balances to journal deltas, assignment/payout source totals,
deposit capacity and application limits. These results concern the current
database snapshot; no record counts were supplied.

The confirmed manual scenario starts with zero balances and an order of S > 100:
issue Invoice; receive S + 50; assign 60; complete shipment; refuse a payout of
20 while debt remains; assign S - 60; pay out 20; receive a separate 10 and
cancel that erroneous receipt with a reason. The expected final state is
available 30, debt 0, order COMPLETED, invoice/PDF amount S, with actor/reason
history and distinct Returned/Cancelled entries. The user confirmed the scenario
and the repeated diagnostic.

Direct navigation is implemented in the staff order's Financial summary:
Customer account opens the exact linked financial account, including legal
accounts when the same customer also has a personal account. Back to order
retains the order page/history parameters and original list context.
The account keeps Back to accounts for ordinary account-list entry.
External return addresses, orders using another account and out-of-range order
IDs are rejected. Two new navigation tests, existing order/account-view modules
and scoped Ruff passed. Durations were not supplied.
Model relationships and the model diagrams are unchanged.

<a id="one-c-import-deferred"></a>

### 1C scope and deferral — user decision on 2026-12-03

The existing 1C database is currently inaccessible to the user. The whole 1C
work item, including contract preparation, is deferred to the start of PHASE 25
until access is available. The agreed first scope is **1C → Shop_ePower:
in-stock products and their prices**. Order, shipment and money exchange are
outside this initial scope. Configuration/release, price types and meaning,
availability data and transport remain undecided.
This explicitly replaces the former order/shipment/money integration proposal.
No integration implementation or contract draft has been created.
1C access and the contract are removed from the PHASE 23 exit gates.

<a id="phase-23-final-checkpoint"></a>

### Final verified result — 3 December 2026

PHASE 23 implementation and acceptance checks are complete.
The result is committed and published as `9497e98`.

- Full suite: **1214 tests passed in 1284.832 seconds** on 2026-12-03.
- Project-wide Ruff: All checks passed.
- Model/migration consistency: No changes detected.
- git diff --check: no whitespace errors; only LF/CRLF warnings.
- Current-database reconciliation before and after the main manual website
  money workflow: Issues: 0.
- The full run includes 8 new financial/invoice concurrency scenarios and
  2 order/account navigation tests. No unfinished RED remains.

The invoice fix locks and re-reads the order, validates its current data and
holds the shared company-settings lock through number calculation and
document/item persistence. The direct Customer account / Back to order links
retain the linked account and original navigation context.
No model relationships or diagrams changed in this closing block.

Earlier checkpoints remain historical records: the 1204-test run on 2026-12-02
found one obsolete filter assertion, which was corrected; the current full
green result supersedes that checkpoint. The lower count than the former
1242-test suite reflects removal of obsolete workflow tests followed by ten
new closing checks.

Navigation was committed as f275fd1 and legacy-payment retirement as 63fa377.
Final invoice/navigation/concurrency changes and documentation are committed
and published as `9497e98`.

<a id="item-editing-next-session"></a>

### Next checkpoint

1. Start [PHASE 24 — RU/ENG localization](phase-24-ru-en-localization.md):
   tools and test-language strategy, Russian default behavior, switching,
   the base template and navbar.
2. PHASE 25 imports in-stock products and prices from 1C. Contract and
   connectivity remain deferred until database access; configuration/release,
   price meaning/types and transport remain undecided.
3. PHASE 26 is a controlled internet pilot without real sales or live
   external payments.

This decision on 2026-12-03 replaces the previous future phase order 24/25.
PHASE 23 is closed; localization does not depend on 1C access.

For existing behavior, provide a compact block of necessary tests and run it
together. Use suitable subTest variants and shared fixtures/helpers. Targeted
red/implementation/green remains appropriate for new logic or a found error.
Application code, migrations, tests, Ruff and Git remain user-run; the assistant
reads, explains and maintains agreed documentation.

Preserve receipt/assignment/payout separation, LIFO release of excess prepayment
and independent fulfillment/settlement.

## Verification Gates

- Before shipment, assigning an available 100 leaves freely available funds
  at zero and debt at zero. Another order cannot use the same money.
  Removing that assignment restores 100 without reversing the real receipt.
- FIFO source portions are bounded by their active use across all orders
  of the same account. Reversed deposits are excluded; reversed assignments
  no longer consume order/deposit capacity, but their history is retained.
- Whole-assignment cancellation is idempotent for the same request and key;
  a different-key second cancellation is rejected without another credit.
  Correcting an amount requires cancellation followed by a new assignment.
- Shipment accounts for assigned prepayment once: a fully covered order has
  neither a second deduction nor an outstanding unpaid debt.
- Fulfillment and settlement remain independent. Removing payment from a
  shipped order restores the corresponding debt but retains `COMPLETED`.
  Other assignments remain intact.
- Managers and administrators may remove an assignment only with a non-blank
  reason and append-only history containing actor, time, amount, and order.
- Order cancellation releases assigned funds for reuse and blocks new
  assignments; it does not automatically refund cash or a bank receipt.
- Customer order cancellation keeps its owner/`NEW` checks and records the
  initiating user in financial history without allowing manual assignment
  cancellation. A release failure rolls back order cancellation and related
  transactional changes for both customer and staff paths.
- Real manual cash/bank refunds are atomic, idempotent money-out operations,
  bounded by refundable available funds, with required reasons and history.
  They are not the positive-delta `record_customer_refund()` operation.
- Active `FAILED` paths are absent; historical records and applied
  migrations remain preserved.
- Checkout through the website or API saves the selected payment preference
  but creates no `Payment`, receipt transaction, or account credit. An order
  awaiting payment does not require a pending receipt record.
- Office-payment selection and actual office receipt registration have
  separate tests: the former creates no payment or invoice; the latter
  creates `Payment` directly in `PAID` for the amount received, exactly one
  ledger credit, and the corresponding available-balance increase.
- Failed receipt registration rolls back the payment, credit, and balance;
  retrying it duplicates none of them. Bank receipts follow the same rule.
- An `Invoice` may be issued before any receipt without a fictitious payment.
  Issuance and allocation do not create `Payment` records.
- Both staff roles may issue and cancel Invoice through the website and API.
  A required cancellation reason, actor, time, and original document number
  survive reissue. A replacement has a distinct identity and number; the
  database permits only one issued invoice per order.
- Client invoice data/PDF access checks order ownership without requiring
  a payment. Staff history is paginated and preserves list-return context.
- Before enabling order-item edits, preserve historical invoice item
  snapshots so re-downloading a cancelled document cannot rewrite its contents.
- No view, admin action, signal, or unrelated service writes balances
  directly.
- Idempotency, uniqueness, non-negative balances, and account ownership
  remain enforced.
- Order, full shipment, source of customer funds, allocation, and remaining
  obligation can be traced without double counting.
- Multiple confirmed payments may fund one order; each receipt is credited
  once, and one full shipment can be settled in separate manual allocations.
- Pre-shipment item edits preserve actual confirmed receipts, keep stock
  reservations, assigned funds, available balance and order totals consistent,
  and require cancellation before replacing an issued invoice.
  Excess assigned prepayment returns to available funds atomically in LIFO
  order using original sources; no excess means no financial changes.
  Post-shipment edits and removal of the last line are rejected.
- Adding the same product later never extends an old-price order item:
  existing prices stay fixed, while the new quantity uses a validated
  current selling price and separate supplier/stock reservations.
- Reducing quantity changes only the price batch selected by the manager;
  other batches keep their prices and reservations.
- Missing reasons reject order edits without changing data. Each successful
  line edit creates one history entry. Batch addition accepts one shared reason
  and records it for each added line. A failed atomic batch creates no entries
  and leaves totals and reservations unchanged.
- Customer views and APIs show the revised order but do not expose the
  manager's reason or internal change-history entries.
- Manager edits do not wait for an in-app customer approval. Existing
  cancellation permissions remain in force; this rule does not permit
  cancellation or item edits after shipment.
- Checkout without the matching personal or legal account fails clearly and
  atomically; it does not create an account as a side effect.
- Failed writes roll back ledger and linkage changes; concurrent requests
  cannot allocate the same available funds twice.
- A reversal cannot silently invalidate a dependent allocation.
- Recording an actual receipt credits available funds once but never
  allocates them by itself. Only an explicit staff action settles a selected
  order and amount. Correcting a receipt with dependent allocations is
  rejected until those allocations and its credit are safely reversed in
  order.
- Customers see only their own account balances: freely available funds,
  order-assigned prepayment, and debt without double counting, separately
  for personal and legal accounts.
- Completing an order confirms exactly one full shipment and creates debt
  exactly once. The order may be complete while its debt remains unpaid.
  The staff order-level debt list agrees with the unpaid shipment obligations,
  and a confirmed office or bank-transfer receipt is required to settle them.
- Agreed order, payment, invoice, and PHASE 22 scenarios remain covered by
  green tests. Old expectations of an automatically created pending payment
  at checkout are updated to the newly agreed business rule.
