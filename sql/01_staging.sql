-- 01_staging.sql
-- Standardize each source so records can be compared.
-- Grain: one row per source record.

DROP TABLE IF EXISTS stg_credentialing;
CREATE TABLE stg_credentialing AS
SELECT
    cred_id,
    TRIM(npi)                               AS npi,
    UPPER(TRIM(first_name))                 AS first_name,
    UPPER(TRIM(last_name))                  AS last_name,
    TRIM(specialty)                         AS specialty,
    TRIM(department)                        AS department,
    credential_status
FROM raw_credentialing_providers;

DROP TABLE IF EXISTS stg_hr;
CREATE TABLE stg_hr AS
SELECT
    employee_id,
    REPLACE(TRIM(npi), '-', '')                                   AS npi,
    TRIM(npi)                                                     AS npi_raw,
    -- HR stores "Last, First"
    UPPER(TRIM(SUBSTR(full_name, INSTR(full_name, ',') + 1)))     AS first_name,
    UPPER(TRIM(SUBSTR(full_name, 1, INSTR(full_name, ',') - 1)))  AS last_name,
    TRIM(home_department)                                         AS department,
    employment_status,
    hire_date
FROM raw_hr_employees;

DROP TABLE IF EXISTS stg_billing;
CREATE TABLE stg_billing AS
SELECT
    billing_provider_id,
    TRIM(npi)                                                        AS npi,
    -- Remove titles and extra spaces, then upper-case for matching
    UPPER(TRIM(REPLACE(REPLACE(REPLACE(provider_name, 'Dr. ', ''), '  ', ' '), '  ', ' '))) AS provider_name,
    billing_status,
    CAST(ytd_charges AS REAL)                                        AS ytd_charges
FROM raw_billing_providers;
