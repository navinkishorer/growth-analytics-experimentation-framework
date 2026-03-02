DROP TABLE IF EXISTS mart_funnel_daily;

CREATE TABLE mart_funnel_daily AS
WITH user_windows AS (
  SELECT
    u.user_id,
    u.signup_ts::date AS signup_date,
    u.signup_ts,
    u.signup_ts + INTERVAL '14 day' AS funnel_window_end
  FROM stg_users u
),
stage_flags AS (
  SELECT
    w.signup_date,
    w.user_id,
    MAX(CASE WHEN e.event_name = 'landing_view' THEN 1 ELSE 0 END) AS did_visit,
    MAX(CASE WHEN e.event_name = 'signup' THEN 1 ELSE 0 END) AS did_signup,
    MAX(CASE WHEN e.event_name = 'activate' AND e.event_ts <= w.funnel_window_end THEN 1 ELSE 0 END) AS did_activate,
    MAX(CASE WHEN e.event_name = 'purchase' AND e.event_ts <= w.funnel_window_end THEN 1 ELSE 0 END) AS did_purchase
  FROM user_windows w
  LEFT JOIN stg_events e
    ON w.user_id = e.user_id
   AND e.event_ts >= w.signup_ts - INTERVAL '1 day'
   AND e.event_ts <= w.funnel_window_end
  GROUP BY 1, 2
)
SELECT
  signup_date AS metric_date,
  COUNT(*) AS users,
  SUM(did_visit) AS stage_visit_users,
  SUM(did_signup) AS stage_signup_users,
  SUM(did_activate) AS stage_activate_users,
  SUM(did_purchase) AS stage_purchase_users,
  CASE WHEN SUM(did_visit) = 0 THEN 0 ELSE SUM(did_signup)::DOUBLE PRECISION / SUM(did_visit) END AS visit_to_signup,
  CASE WHEN SUM(did_signup) = 0 THEN 0 ELSE SUM(did_activate)::DOUBLE PRECISION / SUM(did_signup) END AS signup_to_activate,
  CASE WHEN SUM(did_activate) = 0 THEN 0 ELSE SUM(did_purchase)::DOUBLE PRECISION / SUM(did_activate) END AS activate_to_purchase,
  CASE WHEN SUM(did_visit) = 0 THEN 0 ELSE SUM(did_purchase)::DOUBLE PRECISION / SUM(did_visit) END AS visit_to_purchase
FROM stage_flags
GROUP BY 1
ORDER BY 1;
