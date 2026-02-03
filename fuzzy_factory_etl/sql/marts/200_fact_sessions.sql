CREATE OR REPLACE TABLE mart.fact_sessions AS
WITH first_last AS (
  SELECT
    website_session_id,
    MIN(created_at) AS session_start_at,
    MAX(created_at) AS session_end_at,
    COUNT(*) AS pageviews
  FROM stg.pageviews
  GROUP BY 1
),
entry_exit AS (
  SELECT
    website_session_id,
    ARG_MIN(pageview_url, created_at) AS landing_page,
    ARG_MAX(pageview_url, created_at) AS exit_page
  FROM stg.pageviews
  GROUP BY 1
)
SELECT
  s.website_session_id,
  s.created_at AS session_created_at,
  s.created_at::DATE AS session_date,
  s.user_id,
  s.is_repeat_session,
  s.device_type,
  s.utm_source,
  s.utm_campaign,
  s.utm_content,
  s.http_referer,
  s.traffic_type,
  fl.session_start_at,
  fl.session_end_at,
  COALESCE(fl.pageviews, 0) AS pageviews,
  ee.landing_page,
  ee.exit_page
FROM stg.sessions s
LEFT JOIN first_last fl USING (website_session_id)
LEFT JOIN entry_exit ee USING (website_session_id);
