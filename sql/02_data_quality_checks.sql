-- 02_data_quality_checks.sql
-- Each rule returns: rule_id, dimension, description, failed, total.
-- Rules map to docs/data-quality-rules.md.

DROP TABLE IF EXISTS dq_results;
CREATE TABLE dq_results AS

SELECT 'DQ-01' AS rule_id, 'Completeness' AS dimension,
       'HR record has an NPI' AS description,
       SUM(CASE WHEN npi_raw IS NULL OR npi_raw = '' THEN 1 ELSE 0 END) AS failed,
       COUNT(*) AS total
FROM stg_hr

UNION ALL
SELECT 'DQ-02', 'Validity',
       'HR NPI is stored as exactly 10 digits (no dashes, no missing digits)',
       SUM(CASE WHEN LENGTH(npi_raw) <> 10 OR npi_raw GLOB '*[^0-9]*' THEN 1 ELSE 0 END),
       COUNT(*)
FROM stg_hr

UNION ALL
SELECT 'DQ-03', 'Uniqueness',
       'One billing record per NPI',
       (SELECT COUNT(*) FROM stg_billing) - (SELECT COUNT(DISTINCT npi) FROM stg_billing),
       (SELECT COUNT(*) FROM stg_billing)

UNION ALL
SELECT 'DQ-04', 'Consistency',
       'HR department matches credentialing department',
       SUM(CASE WHEN h.department <> c.department THEN 1 ELSE 0 END),
       COUNT(*)
FROM stg_hr h JOIN stg_credentialing c ON c.npi = h.npi

UNION ALL
SELECT 'DQ-05', 'Consistency',
       'Providers active in billing are active in HR',
       SUM(CASE WHEN h.employment_status <> 'Active' OR h.npi IS NULL THEN 1 ELSE 0 END),
       COUNT(*)
FROM (SELECT DISTINCT npi FROM stg_billing WHERE billing_status = 'Active') b
LEFT JOIN stg_hr h ON h.npi = b.npi

UNION ALL
SELECT 'DQ-06', 'Completeness',
       'Every credentialed provider exists in HR',
       SUM(CASE WHEN h.npi IS NULL THEN 1 ELSE 0 END),
       COUNT(*)
FROM stg_credentialing c LEFT JOIN stg_hr h ON h.npi = c.npi;
