CREATE OR REPLACE TABLE stg.orders AS
SELECT
  order_id,
  created_at,
  website_session_id,
  user_id,
  primary_product_id,
  items_purchased,
  price_usd,
  cogs_usd,
  (price_usd - cogs_usd) AS gross_margin_usd
FROM raw.orders;
