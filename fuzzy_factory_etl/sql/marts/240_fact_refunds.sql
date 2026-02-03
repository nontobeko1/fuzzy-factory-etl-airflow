CREATE OR REPLACE TABLE mart.fact_refunds AS
SELECT
  r.order_item_refund_id,
  r.created_at AS refund_at,
  r.created_at::DATE AS refund_date,
  r.order_id,
  r.order_item_id,
  oi.product_id,
  p.product_name,
  r.refund_amount_usd
FROM stg.refunds r
LEFT JOIN stg.order_items oi USING (order_item_id)
LEFT JOIN mart.dim_products p USING (product_id);
