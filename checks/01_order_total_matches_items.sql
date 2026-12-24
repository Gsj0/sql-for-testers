-- An order's total should equal the sum of its items.
-- First version, kept as the failing case the tests caught:
--   WHERE o.total_cents <> (SELECT SUM(quantity * unit_price_cents) ...)
-- A NULL total makes the comparison NULL, not true, so order 1004 was invisible.
SELECT o.id AS order_id, o.total_cents, items.sum_cents
FROM orders o
JOIN (SELECT order_id, SUM(quantity * unit_price_cents) AS sum_cents
      FROM order_items GROUP BY order_id) items
  ON items.order_id = o.id
WHERE o.total_cents IS NOT items.sum_cents;
