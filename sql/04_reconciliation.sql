-- 04_reconciliation.sql
-- Exception queue: every provider that needs a data steward's attention.
-- Grain: one row per provider per exception type.

DROP TABLE IF EXISTS reconciliation_exceptions;
CREATE TABLE reconciliation_exceptions AS

-- Billing charges for someone HR shows as terminated: compliance and revenue risk
SELECT m.npi, m.last_name, m.first_name,
       'Terminated in HR but active in billing' AS exception_type,
       'Critical' AS severity, 'Revenue Cycle + HR' AS owner, m.ytd_charges
FROM provider_master m
WHERE m.employment_status = 'Terminated' AND m.in_billing = 1

UNION ALL
SELECT m.npi, m.last_name, m.first_name,
       'Credentialed but missing from HR (or NPI unmatched)', 'High', 'HR', m.ytd_charges
FROM provider_master m
WHERE m.in_credentialing = 1 AND m.in_hr = 0

UNION ALL
SELECT h.npi, h.last_name, h.first_name,
       'HR department differs from credentialing', 'Medium', 'Department administrator', 0
FROM stg_hr h JOIN stg_credentialing c ON c.npi = h.npi
WHERE h.department <> c.department

UNION ALL
SELECT m.npi, m.last_name, m.first_name,
       'Duplicate billing records', 'Medium', 'Revenue Cycle', m.ytd_charges
FROM provider_master m
WHERE m.billing_records > 1

UNION ALL
SELECT m.npi, m.last_name, m.first_name,
       'Active in HR, not set up in billing', 'Low', 'Department administrator', 0
FROM provider_master m
WHERE m.employment_status = 'Active' AND m.in_billing = 0;

-- Summary by exception type, for the dashboard
DROP TABLE IF EXISTS reconciliation_summary;
CREATE TABLE reconciliation_summary AS
SELECT exception_type, severity, owner,
       COUNT(*)                   AS providers,
       ROUND(SUM(ytd_charges), 0) AS ytd_charges_at_risk
FROM reconciliation_exceptions
GROUP BY exception_type, severity, owner
ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END,
         providers DESC;
