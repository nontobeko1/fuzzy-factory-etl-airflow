CREATE OR REPLACE TABLE mart.fact_pageviews AS
SELECT
  pv.website_pageview_id,
  pv.created_at AS pageview_at,
  pv.created_at::DATE AS pageview_date,
  pv.website_session_id,
  s.user_id,
  s.device_type,
  s.traffic_type,
  s.utm_source,
  s.utm_campaign,
  pv.pageview_url
FROM stg.pageviews pv
LEFT JOIN stg.sessions s USING (website_session_id);
