CREATE OR REPLACE TABLE mart.fact_orders AS
SELECT
  o.order_id,
  o.created_at AS order_at,
  o.created_at::DATE AS order_date,
  o.website_session_id,
  s.user_id,
  s.device_type,
  s.traffic_type,
  s.utm_source,
  s.utm_campaign,
  o.primary_product_id,
  p.product_name AS primary_product_name,
  o.items_purchased,
  o.price_usd AS order_revenue_usd,
  o.cogs_usd AS order_cogs_usd,
  o.gross_margin_usd AS order_gross_margin_usd
FROM stg.orders o
LEFT JOIN stg.sessions s USING (website_session_id)
LEFT JOIN mart.dim_products p ON p.product_id = o.primary_product_id;
