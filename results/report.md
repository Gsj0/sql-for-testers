# Data checks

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
