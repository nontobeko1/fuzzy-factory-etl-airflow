CREATE OR REPLACE TABLE stg.pageviews AS
SELECT
  website_pageview_id,
  created_at,
  website_session_id,
  pageview_url
FROM raw.website_pageviews;
