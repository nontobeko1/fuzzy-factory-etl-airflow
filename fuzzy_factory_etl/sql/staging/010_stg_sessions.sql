CREATE OR REPLACE TABLE stg.sessions AS
SELECT
  website_session_id,
  created_at,
  user_id,
  is_repeat_session,
  NULLIF(utm_source, '') AS utm_source,
  NULLIF(utm_campaign, '') AS utm_campaign,
  NULLIF(utm_content, '') AS utm_content,
  NULLIF(device_type, '') AS device_type,
  NULLIF(http_referer, '') AS http_referer,
  CASE
    WHEN utm_source IS NULL AND http_referer IS NULL THEN 'direct'
    WHEN utm_source IS NULL AND http_referer IS NOT NULL THEN 'referral'
    ELSE 'paid'
  END AS traffic_type
FROM raw.website_sessions;
