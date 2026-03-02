DROP TABLE IF EXISTS mart_aarrr_daily;

CREATE TABLE mart_aarrr_daily AS
WITH signups AS (
  SELECT
    user_id,
    signup_ts::date AS signup_date
  FROM stg_users
),
activation AS (
  SELECT
    s.signup_date,
    COUNT(DISTINCT s.user_id) AS activated_users
  FROM signups s
  JOIN stg_events e
    ON s.user_id = e.user_id
   AND e.event_name = 'activate'
   AND e.event_ts::date BETWEEN s.signup_date AND s.signup_date + INTERVAL '7 day'
  GROUP BY 1
),
retention AS (
  SELECT
    s.signup_date,
    COUNT(DISTINCT CASE WHEN e.event_ts::date = s.signup_date + INTERVAL '1 day' THEN s.user_id END) AS d1_retained_users,
    COUNT(DISTINCT CASE WHEN e.event_ts::date = s.signup_date + INTERVAL '7 day' THEN s.user_id END) AS d7_retained_users,
    COUNT(DISTINCT CASE WHEN e.event_ts::date = s.signup_date + INTERVAL '30 day' THEN s.user_id END) AS d30_retained_users
  FROM signups s
  LEFT JOIN stg_events e
    ON s.user_id = e.user_id
   AND e.event_name = 'app_open'
  GROUP BY 1
),
revenue AS (
  SELECT
    event_ts::date AS metric_date,
    SUM(revenue_usd) AS revenue_usd
  FROM stg_events
  WHERE event_name = 'purchase'
  GROUP BY 1
),
referral AS (
  SELECT
    event_ts::date AS metric_date,
    COUNT(DISTINCT user_id) AS referral_users
  FROM stg_events
  WHERE event_name = 'referral'
  GROUP BY 1
),
acquisition AS (
  SELECT
    signup_date AS metric_date,
    COUNT(DISTINCT user_id) AS acquired_users
  FROM signups
  GROUP BY 1
)
SELECT
  a.metric_date,
  a.acquired_users,
  COALESCE(act.activated_users, 0) AS activated_users,
  COALESCE(r.d1_retained_users, 0) AS d1_retained_users,
  COALESCE(r.d7_retained_users, 0) AS d7_retained_users,
  COALESCE(r.d30_retained_users, 0) AS d30_retained_users,
  COALESCE(rev.revenue_usd, 0) AS revenue_usd,
  COALESCE(ref.referral_users, 0) AS referral_users,
  CASE WHEN a.acquired_users = 0 THEN 0 ELSE COALESCE(act.activated_users, 0)::DOUBLE PRECISION / a.acquired_users END AS activation_rate,
  CASE WHEN a.acquired_users = 0 THEN 0 ELSE COALESCE(r.d1_retained_users, 0)::DOUBLE PRECISION / a.acquired_users END AS d1_retention_rate,
  CASE WHEN a.acquired_users = 0 THEN 0 ELSE COALESCE(r.d7_retained_users, 0)::DOUBLE PRECISION / a.acquired_users END AS d7_retention_rate,
  CASE WHEN a.acquired_users = 0 THEN 0 ELSE COALESCE(r.d30_retained_users, 0)::DOUBLE PRECISION / a.acquired_users END AS d30_retention_rate,
  CASE WHEN a.acquired_users = 0 THEN 0 ELSE COALESCE(ref.referral_users, 0)::DOUBLE PRECISION / a.acquired_users END AS referral_rate
FROM acquisition a
LEFT JOIN activation act ON a.metric_date = act.signup_date
LEFT JOIN retention r ON a.metric_date = r.signup_date
LEFT JOIN revenue rev ON a.metric_date = rev.metric_date
LEFT JOIN referral ref ON a.metric_date = ref.metric_date
ORDER BY a.metric_date;
