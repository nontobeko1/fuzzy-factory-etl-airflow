CREATE OR REPLACE TABLE stg.products AS
SELECT
  product_id,
  created_at,
  product_name
FROM raw.products;
