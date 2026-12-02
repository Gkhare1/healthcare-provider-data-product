# Metric Definitions and Survivorship Rules

## Survivorship: which system wins
| Attribute | Source of truth | Fallback | Why |
|---|---|---|---|
| NPI | Credentialing | HR (after standardization), billing | Verified during credentialing |
| First and last name | Credentialing | HR | Legal name verified during credentialing |
| Specialty | Credentialing | — | Clinical privileges define specialty |
| Home department | HR | Credentialing | HR owns the appointment and funding |
| Employment status | HR | — | HR is the system of record for hire and termination |
| YTD charges | Billing | — | Summed across duplicate billing records |

## Metrics

### Active provider count
- **Definition:** providers in the provider master with HR employment status = Active
- **Grain:** NPI
- **Owner:** Finance

### Exception rate
- **Definition:** providers with at least one reconciliation exception ÷ providers in the master
- **Target:** < 3%
- **Owner:** Data governance lead

### Critical exceptions open
- **Definition:** count of open Critical exceptions (terminated in HR but active in billing)
- **Target:** 0 open more than 2 business days
- **Owner:** Revenue Cycle manager with HR

### Data quality pass rate
- **Definition:** (total − failed) ÷ total, for each rule in [data-quality-rules.md](data-quality-rules.md)
- **Owner:** Data steward for each rule
