-- 03_provider_master.sql
-- Build one governed record per provider (the "golden record").
-- Grain: one row per NPI.
-- Survivorship rules (see docs/metric-definitions.md):
--   Name, specialty      -> credentialing (clinical source of truth)
--   Department, status   -> HR (employment source of truth)
--   Charges              -> billing (summed across duplicate billing records)

DROP TABLE IF EXISTS provider_master;
CREATE TABLE provider_master AS
WITH all_npis AS (
    SELECT npi FROM stg_credentialing
    UNION SELECT npi FROM stg_hr WHERE LENGTH(npi) = 10
    UNION SELECT npi FROM stg_billing
),
billing AS (
    SELECT npi,
           COUNT(*)          AS billing_records,
           SUM(ytd_charges)  AS ytd_charges
    FROM stg_billing
    GROUP BY npi
)
SELECT
    a.npi,
    COALESCE(c.first_name, h.first_name)    AS first_name,
    COALESCE(c.last_name,  h.last_name)     AS last_name,
    c.specialty,
    COALESCE(h.department, c.department)    AS department,
    h.employment_status,
    CASE WHEN c.npi IS NOT NULL THEN 1 ELSE 0 END AS in_credentialing,
    CASE WHEN h.npi IS NOT NULL THEN 1 ELSE 0 END AS in_hr,
    CASE WHEN b.npi IS NOT NULL THEN 1 ELSE 0 END AS in_billing,
    COALESCE(b.billing_records, 0)          AS billing_records,
    COALESCE(b.ytd_charges, 0)              AS ytd_charges
FROM all_npis a
LEFT JOIN stg_credentialing c ON c.npi = a.npi
LEFT JOIN stg_hr h            ON h.npi = a.npi
LEFT JOIN billing b           ON b.npi = a.npi;
