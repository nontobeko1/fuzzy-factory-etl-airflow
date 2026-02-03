CREATE OR REPLACE TABLE stg.order_items AS
SELECT
  order_item_id,
  created_at,
  order_id,
  product_id,
  is_primary_item,
  price_usd,
  cogs_usd,
  (price_usd - cogs_usd) AS gross_margin_usd
FROM raw.order_items;
