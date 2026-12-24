-- A customer with no orders is worth a question, not necessarily a bug.
SELECT c.id AS customer_id, c.email
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
