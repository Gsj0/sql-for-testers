# SQL checks a tester can actually trust, after three of mine were wrong

A shop database with eight defects planted in it, eight SQL checks that are meant to find them, and a runner that tells you when a check has gone quiet. The interesting part is that three of my checks were wrong before any of them found a product problem.

## What is here

- `schema.sql`: customers, orders, order_items, payments, refunds. The shape a tester usually inherits.
- `seed.py`: builds the database and plants eight defects, each listed in `DEFECTS` so the checks have something to find and the tests have something to prove.
- `checks/*.sql`: eight checks, each a plain `SELECT` that returns offending rows. No framework, no ORM, so you can paste any of them into a SQL console at 2am.
- `expectations.json`: what each check must find. A check that returns zero rows when a defect exists is a check that has gone quiet, and that is the failure mode this project is about.
- `run_checks.py`: builds the database, runs every check, writes `results/report.md`, and exits non-zero if any check missed its defect.
- `test/test_checks.py`: six tests, including one that proves the naive version of a check really does miss what the fixed version catches.

## The three mistakes, in the order I made them

**1. `<>` is not true when either side is NULL.** The first version of the totals check was:

```sql
WHERE o.total_cents <> (SELECT SUM(quantity * unit_price_cents) ...)
```

Order 1004 has items and a `NULL` total. `NULL <> 2500` is `NULL`, not true, so the row was invisible. The check looked green and the defect was in the database the whole time. The fix is `IS NOT`:

```sql
WHERE o.total_cents IS NOT items.sum_cents
```

`IS NOT` treats NULL as a value, so 1004 shows up. The test `test_the_naive_comparison_really_does_miss_it` runs the old query and asserts it returns only order 1003, which is the proof the change was needed rather than cosmetic.

**2. A sensible-looking filter hid a duplicate.** The duplicate line-item check had `WHERE quantity > 0`, on the reasoning that a zero-quantity line is not a real line. That filter also removed one of the two duplicated lines in order 1009, so the check found nothing. The fix was to drop the filter: a duplicate is a duplicate whether or not one of the copies has a quantity.

**3. The expectation was keyed on the wrong column.** The refund check returned `refund_id` first, and the expectation file was written against `order_id`, so a correct check looked like a miss. Nothing was wrong with the SQL; the harness was comparing two different things. The fix was to lead with `order_id`, which is also what a tester wants to see first.

## The run

8 checks against a database with 8 planted defects.

| Check | Rows returned | Planted defect found |
| --- | --- | --- |
| 01_order_total_matches_items | 2 | yes |
| 02_paid_without_payment | 1 | yes |
| 03_payment_exceeds_total | 1 | yes |
| 04_refund_exceeds_payment | 1 | yes |
| 05_future_dates | 1 | yes |
| 06_zero_quantity_items | 1 | yes |
| 07_customers_without_orders | 1 | yes |
| 08_duplicate_line_items | 1 | yes |

## What each check is looking for

- **01_order_total_matches_items**: one total that disagrees with its items, one NULL total with items present. Returned 2 row(s).
- **02_paid_without_payment**: a paid order with no payment. Returned 1 row(s).
- **03_payment_exceeds_total**: a payment larger than the order. Returned 1 row(s).
- **04_refund_exceeds_payment**: a refund larger than its payment. Returned 1 row(s).
- **05_future_dates**: an order placed in 2099. Returned 1 row(s).
- **06_zero_quantity_items**: a line with quantity 0. Returned 1 row(s).
- **07_customers_without_orders**: a customer with no orders. Returned 1 row(s).
- **08_duplicate_line_items**: the same sku twice in one order. Returned 1 row(s).

## Rows

### 01_order_total_matches_items

| order_id | total_cents | sum_cents |
| --- | --- | --- |
| 1003 | 5000 | 4900 |
| 1004 |  | 2500 |

### 02_paid_without_payment

| order_id | status |
| --- | --- |
| 1005 | paid |

### 03_payment_exceeds_total

| order_id | amount_cents | total_cents |
| --- | --- | --- |
| 1006 | 1800 | 1500 |

### 04_refund_exceeds_payment

| order_id | refund_id | amount_cents | paid_cents |
| --- | --- | --- | --- |
| 1007 | 1 | 2500 | 2000 |

### 05_future_dates

| order_id | placed_at |
| --- | --- |
| 1008 | 2099-01-01 |

### 06_zero_quantity_items

| order_id | item_id | sku | quantity |
| --- | --- | --- | --- |
| 1010 | 12 | SKU-J | 0 |

### 07_customers_without_orders

| customer_id | email |
| --- | --- |
| 3 | c@example.test |

### 08_duplicate_line_items

| order_id | sku | lines |
| --- | --- | --- |
| 1009 | SKU-I | 2 |

## What a check that has gone quiet looks like

The runner does not ask "did the SQL run". It asks "did this check return the rows that are known to be there". That is the only version of a data check worth having: a query with a typo in a column name returns nothing, and a green dashboard built on it is worse than no dashboard.

The same idea is why `expectations.json` is a separate file rather than a comment. It is the contract between the person who planted the defect and the check that is supposed to find it, and it can be reviewed on its own.

## What this does not do

- One database, eight checks, planted defects. It is a teaching set, not a schema for your product.
- SQLite syntax. `IS NOT` works in Postgres too, but `date('now')` and the date strings are SQLite.
- No performance work. Every check is a full scan, which is fine at ten orders and is not fine at ten million.

## How to run it

```bash
python3 run_checks.py                      # builds the database, runs the checks, writes results/report.md
python3 -m unittest discover -s test -v    # the six tests
```

## Links

- Repository: https://github.com/Gsj0/sql-for-testers
- Tags: #QA #Testing #SQL #DataQuality
- Write-up: https://dev.to/usifz/null-is-not-unequal-three-sql-checks-i-had-to-fix-50p4
- Bluesky: https://bsky.app/profile/usifz.bsky.social/post/3n5fuckbv4c2c
- X post: pending (X is quiet this week)
