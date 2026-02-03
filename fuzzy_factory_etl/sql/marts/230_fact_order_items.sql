CREATE OR REPLACE TABLE mart.fact_order_items AS
SELECT
  oi.order_item_id,
  oi.created_at AS order_item_at,
  oi.created_at::DATE AS order_item_date,
  oi.order_id,
  o.website_session_id,
  o.user_id,
  oi.product_id,
  p.product_name,
  oi.is_primary_item,
  oi.price_usd AS item_revenue_usd,
  oi.cogs_usd AS item_cogs_usd,
  oi.gross_margin_usd AS item_gross_margin_usd
FROM stg.order_items oi
LEFT JOIN stg.orders o USING (order_id)
LEFT JOIN mart.dim_products p USING (product_id);
