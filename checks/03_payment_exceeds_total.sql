-- A payment must not be larger than the order it pays for.
SELECT p.order_id, p.amount_cents, o.total_cents
FROM payments p
JOIN orders o ON o.id = p.order_id
WHERE o.total_cents IS NOT NULL AND p.amount_cents > o.total_cents;
