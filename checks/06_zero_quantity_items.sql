-- A line item with no quantity is a data error, not a free product.
SELECT order_id, id AS item_id, sku, quantity
FROM order_items
WHERE quantity <= 0;
