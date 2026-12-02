# Pipeline results

- Providers in master: **500**
- Providers with at least one exception: **86** (17.2%)
- Critical exceptions (terminated but billing): **10**, with **$5,432,056** in YTD charges to review

## Data quality checks

| rule_id | dimension | description | failed | total | pass_rate |
|---|---|---|---|---|---|
| DQ-01 | Completeness | HR record has an NPI | 1 | 488 | 99.8% |
| DQ-02 | Validity | HR NPI is stored as exactly 10 digits (no dashes, no missing digits) | 6 | 488 | 98.8% |
| DQ-03 | Uniqueness | One billing record per NPI | 8 | 472 | 98.3% |
| DQ-04 | Consistency | HR department matches credentialing department | 25 | 485 | 94.8% |
| DQ-05 | Consistency | Providers active in billing are active in HR | 25 | 464 | 94.6% |
| DQ-06 | Completeness | Every credentialed provider exists in HR | 15 | 500 | 97.0% |

## Reconciliation exceptions

| exception_type | severity | owner | providers | ytd_charges_at_risk |
|---|---|---|---|---|
| Terminated in HR but active in billing | Critical | Revenue Cycle + HR | 10 | 5,432,056 |
| Credentialed but missing from HR (or NPI unmatched) | High | HR | 15 | 7,033,115 |
| HR department differs from credentialing | Medium | Department administrator | 25 | 0 |
| Duplicate billing records | Medium | Revenue Cycle | 8 | 2,131,365 |
| Active in HR, not set up in billing | Low | Department administrator | 28 | 0 |
