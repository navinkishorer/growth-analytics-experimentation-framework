DROP TABLE IF EXISTS mart_experiment_user_outcomes;
DROP TABLE IF EXISTS mart_experiment_results;

CREATE TABLE mart_experiment_user_outcomes AS
WITH exposure_base AS (
  SELECT
    e.exposure_id,
    e.user_id,
    e.experiment_key,
    e.variant,
    e.exposure_ts,
    e.exposure_ts + INTERVAL '14 day' AS analysis_window_end
  FROM stg_exposures e
),
outcomes AS (
  SELECT
    b.experiment_key,
    b.variant,
    b.user_id,
    MAX(CASE WHEN ev.event_name = 'purchase' THEN 1 ELSE 0 END) AS converted,
    MAX(CASE WHEN ev.event_name = 'support_ticket' THEN 1 ELSE 0 END) AS guardrail_hit
  FROM exposure_base b
  LEFT JOIN stg_events ev
    ON b.user_id = ev.user_id
   AND ev.event_ts >= b.exposure_ts
   AND ev.event_ts <= b.analysis_window_end
   AND ev.event_name IN ('purchase', 'support_ticket')
  GROUP BY 1, 2, 3
)
SELECT * FROM outcomes;

CREATE TABLE mart_experiment_results AS
SELECT
  experiment_key,
  variant,
  COUNT(*) AS users,
  SUM(converted) AS conversions,
  SUM(guardrail_hit) AS guardrail_hits,
  CASE WHEN COUNT(*) = 0 THEN 0 ELSE SUM(converted)::DOUBLE PRECISION / COUNT(*) END AS conversion_rate,
  CASE WHEN COUNT(*) = 0 THEN 0 ELSE SUM(guardrail_hit)::DOUBLE PRECISION / COUNT(*) END AS guardrail_rate
FROM mart_experiment_user_outcomes
GROUP BY 1, 2
ORDER BY 1, 2;
