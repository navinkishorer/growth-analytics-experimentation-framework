DROP TABLE IF EXISTS stg_users;
DROP TABLE IF EXISTS stg_events;
DROP TABLE IF EXISTS stg_exposures;
DROP TABLE IF EXISTS stg_experiments;

CREATE TABLE stg_users AS
SELECT
  CAST(user_id AS BIGINT) AS user_id,
  CAST(signup_ts AS TIMESTAMP) AS signup_ts,
  CAST(acquisition_channel AS TEXT) AS acquisition_channel,
  CAST(country AS TEXT) AS country
FROM raw_users;

CREATE TABLE stg_events AS
SELECT
  CAST(event_id AS BIGINT) AS event_id,
  CAST(user_id AS BIGINT) AS user_id,
  CAST(event_name AS TEXT) AS event_name,
  CAST(event_ts AS TIMESTAMP) AS event_ts,
  CAST(revenue_usd AS DOUBLE PRECISION) AS revenue_usd,
  CAST(session_id AS TEXT) AS session_id
FROM raw_events;

CREATE TABLE stg_exposures AS
SELECT
  CAST(exposure_id AS BIGINT) AS exposure_id,
  CAST(user_id AS BIGINT) AS user_id,
  CAST(experiment_key AS TEXT) AS experiment_key,
  CAST(variant AS TEXT) AS variant,
  CAST(exposure_ts AS TIMESTAMP) AS exposure_ts
FROM raw_exposures;

CREATE TABLE stg_experiments AS
SELECT
  CAST(experiment_key AS TEXT) AS experiment_key,
  CAST(start_date AS DATE) AS start_date,
  CAST(end_date AS DATE) AS end_date,
  CAST(primary_metric AS TEXT) AS primary_metric,
  CAST(guardrail_metric AS TEXT) AS guardrail_metric
FROM raw_experiments;
