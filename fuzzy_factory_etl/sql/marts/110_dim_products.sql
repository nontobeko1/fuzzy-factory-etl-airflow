CREATE OR REPLACE TABLE mart.dim_products AS
SELECT
  product_id,
  product_name,
  created_at AS product_created_at
FROM stg.products;
