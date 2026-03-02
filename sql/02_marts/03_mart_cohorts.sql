DROP TABLE IF EXISTS mart_cohort_retention;

CREATE TABLE mart_cohort_retention AS
WITH signup_cohorts AS (
  SELECT
    user_id,
    DATE_TRUNC('week', signup_ts)::date AS cohort_week,
    signup_ts::date AS signup_date
  FROM stg_users
),
activity_weeks AS (
  SELECT
    s.cohort_week,
    s.user_id,
    ((DATE_TRUNC('week', e.event_ts)::date - s.cohort_week) / 7) AS week_number
  FROM signup_cohorts s
  JOIN stg_events e
    ON s.user_id = e.user_id
   AND e.event_name = 'app_open'
   AND e.event_ts::date >= s.signup_date
),
cohort_sizes AS (
  SELECT
    cohort_week,
    COUNT(DISTINCT user_id) AS cohort_size
  FROM signup_cohorts
  GROUP BY 1
)
SELECT
  a.cohort_week,
  a.week_number,
  COUNT(DISTINCT a.user_id) AS users_retained,
  c.cohort_size,
  CASE WHEN c.cohort_size = 0 THEN 0 ELSE COUNT(DISTINCT a.user_id)::DOUBLE PRECISION / c.cohort_size END AS retention_rate
FROM activity_weeks a
JOIN cohort_sizes c USING (cohort_week)
WHERE a.week_number BETWEEN 0 AND 12
GROUP BY 1, 2, 4
ORDER BY 1, 2;
