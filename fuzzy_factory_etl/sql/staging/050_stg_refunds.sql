CREATE OR REPLACE TABLE stg.refunds AS
SELECT
  order_item_refund_id,
  created_at,
  order_item_id,
  order_id,
  refund_amount_usd
FROM raw.order_item_refunds;
