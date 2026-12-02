# Data Quality Rules

Implemented in [`sql/02_data_quality_checks.sql`](../sql/02_data_quality_checks.sql). Latest results are in [`results/summary.md`](../results/summary.md).

| Rule | Dimension | Rule | Severity | Threshold | Owner | Action on failure |
|---|---|---|---|---|---|---|
| DQ-01 | Completeness | HR record has an NPI | High | 100% | HR | Exception to HR |
| DQ-02 | Validity | HR NPI stored as exactly 10 digits | Medium | ≥ 99.5% | HR | Auto-fix dashes in staging, route the rest |
| DQ-03 | Uniqueness | One billing record per NPI | Medium | 0 duplicates | Revenue Cycle | Merge or deactivate duplicate |
| DQ-04 | Consistency | HR department = credentialing department | Medium | ≥ 98% | Department administrator | Correct the source record |
| DQ-05 | Consistency | Active in billing ⇒ active in HR | Critical | 100% | Revenue Cycle + HR | Same-day review; hold charges if needed |
| DQ-06 | Completeness | Every credentialed provider exists in HR | High | 100% | HR | Investigate the missing employment record |
