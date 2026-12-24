-- A refund must not exceed the payment it refunds.
SELECT p.order_id, r.id AS refund_id, r.amount_cents, p.amount_cents AS paid_cents
FROM refunds r
JOIN payments p ON p.id = r.payment_id
WHERE r.amount_cents > p.amount_cents;
