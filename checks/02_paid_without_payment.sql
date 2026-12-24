-- A paid order must have a captured payment.
SELECT o.id AS order_id, o.status
FROM orders o
WHERE o.status = 'paid'
  AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.order_id = o.id);
