-- The same sku twice in one order usually means a double add, not two lines.
SELECT order_id, sku, COUNT(*) AS lines
FROM order_items
WHERE quantity > 0
GROUP BY order_id, sku
HAVING COUNT(*) > 1;
