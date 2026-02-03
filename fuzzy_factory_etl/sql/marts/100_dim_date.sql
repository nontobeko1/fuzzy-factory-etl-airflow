CREATE OR REPLACE TABLE mart.dim_date AS
WITH bounds AS (
  SELECT
    MIN(dt) AS min_dt,
    MAX(dt) AS max_dt
  FROM (
    SELECT MIN(created_at)::DATE AS dt FROM stg.sessions
    UNION ALL SELECT MIN(created_at)::DATE AS dt FROM stg.pageviews
    UNION ALL SELECT MIN(created_at)::DATE AS dt FROM stg.orders
    UNION ALL SELECT MAX(created_at)::DATE AS dt FROM stg.sessions
    UNION ALL SELECT MAX(created_at)::DATE AS dt FROM stg.pageviews
    UNION ALL SELECT MAX(created_at)::DATE AS dt FROM stg.orders
  )
),
days AS (
  SELECT * FROM generate_series(
    (SELECT min_dt FROM bounds),
    (SELECT max_dt FROM bounds),
    INTERVAL 1 DAY
  ) AS t(date_day)
)
SELECT
  date_day::DATE AS date_day,
  EXTRACT(YEAR FROM date_day) AS year,
  EXTRACT(MONTH FROM date_day) AS month,
  EXTRACT(DAY FROM date_day) AS day,
  EXTRACT(DOW FROM date_day) AS day_of_week,
  STRFTIME(date_day, '%Y-%m') AS year_month,
  STRFTIME(date_day, '%Y-%W') AS year_week
FROM days;
