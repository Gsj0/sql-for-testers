-- Nothing should be placed in the future.
SELECT o.id AS order_id, o.placed_at
FROM orders o
WHERE o.placed_at > date('now');
