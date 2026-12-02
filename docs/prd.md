# PRD: Provider Master and Reconciliation

| Field | Value |
|---|---|
| Product owner | Gauri Khare |
| Status | Approved (case study) |
| Stakeholders | Finance, HR, Revenue Cycle, Credentialing, Department administrators |

## 1. Problem and decision
- **Business question:** Who are our providers, which department do they belong to, and are they correctly set up to bill?
- **Decisions supported:** Faculty headcount and cost reporting (monthly); billing setup and deactivation (daily); compliance review (as needed).
- **Current state:** Three systems hold provider data with no shared key discipline. Analysts reconcile by hand in spreadsheets, and mismatches surface only when a report looks wrong.

## 2. Users
| Persona | Need | Frequency |
|---|---|---|
| Finance director | Trusted faculty counts and costs by department | Monthly |
| Revenue cycle manager | Know when a terminated provider is still billing | Daily |
| HR / department administrator | Work queue of records to correct | Weekly |
| Compliance officer | Evidence that billing setup matches employment | Quarterly |

## 3. Success metrics
| Metric | Baseline | Target |
|---|---|---|
| Providers with any cross-system exception | 17.2% | < 3% within 2 quarters |
| Critical exceptions open more than 2 business days | Unknown | 0 |
| Analyst hours spent on manual reconciliation | ~20 hrs/month (illustrative) | < 4 hrs/month |

## 4. Scope
**MVP (in scope)**
- Standardize and match providers across 3 systems by NPI
- Six data quality rules with pass rates
- Provider master (one row per NPI) with survivorship rules
- Exception queue by type, severity and owner

**Later**
- Automated owner alerts, trend dashboard, NPPES registry validation, fuzzy name matching

## 5. Requirements
| ID | User story | Acceptance criteria | Priority |
|---|---|---|---|
| R1 | As a finance director, I want one record per provider so that headcount is consistent across reports | Provider master has exactly one row per NPI | Must |
| R2 | As a revenue cycle manager, I want to see terminated providers who are still active in billing so that I can stop non-compliant charges | Every HR-terminated NPI with an active billing record appears as a Critical exception | Must |
| R3 | As a data steward, I want each exception assigned to an owner so that it's fixed at the source | Every exception row has an owner and a severity | Must |
| R4 | As an analyst, I want data quality pass rates so that I can tell if a load is trustworthy | dq_results shows failed, total and pass rate for each rule | Must |
| R5 | As a department administrator, I want department mismatches listed so that I can correct HR | Mismatches listed with NPI and both department values | Should |

## 6. Data
| Source | Grain | Key | Refresh |
|---|---|---|---|
| Credentialing | Provider | NPI | Daily |
| HR / payroll | Employee | Employee ID, NPI | Daily |
| Billing | Billing provider record | Billing ID, NPI | Daily |

- **Privacy:** provider data only, no patient PHI. Access is role-based.
- **Metric definitions:** [metric-definitions.md](metric-definitions.md)
- **Data quality rules:** [data-quality-rules.md](data-quality-rules.md)

## 7. Risks
| Risk | Mitigation |
|---|---|
| NPI missing or malformed in a source | Standardize in staging; route the rest to HR as exceptions |
| Owners don't act on the queue | Severity SLAs, review in a weekly data stewardship meeting |
| Matching on NPI misses providers without one (e.g., some research staff) | Phase 2: secondary match on name + hire date |
