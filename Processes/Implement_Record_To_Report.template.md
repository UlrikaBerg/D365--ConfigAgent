# Record-to-Report Implementation Discovery Workbook

## Process Context

Record-to-Report (R2R) is the end-to-end business process for collecting, analyzing, and reporting financial data. It ensures accurate financial statements and compliance. The process includes defining accounting policies, managing budgets, handling cash and bank transactions, recording financial transactions, closing financial periods, and analyzing financial performance.

## Configuration Summary

High-level configuration needed: legal entities, chart of accounts, financial dimensions, fiscal calendar, posting profiles, currencies, intercompany accounting, general ledger journals, financial period close, financial reporting, audit and compliance controls.

## Data Import Plan

Master data: legal entities, chart of accounts, financial dimensions, currencies, exchange rates, posting profiles, journal types, security roles.

Transactional: opening balances.

Data entities: LegalEntityEntity, MainAccountEntity, FinancialDimensionEntity, CurrencyEntity, ExchangeRateEntity, LedgerPostingProfileEntity, JournalNameEntity, SecurityRoleEntity.

## How to Use This Workbook

This workbook is the authoritative source for R2R configuration. Use it to drive D365 setup, data migration, validation, and build agent execution. Sections are organized by BPC process areas. Populate TBC fields with evidence or decisions.

## Company Profile and Scope

Company: Fabrikam Industrial Services (Fictional)

Legal Entities: USMF (United States), USSE (United States Services), DEMF (Germany), GBMF (United Kingdom)

Go-live: All four legal entities live day one.

Master Company: USMF

## Detailed Configuration Guidance and Discovery Questions

### Define Accounting Policies

#### Legal Entities
- **Configuration**: Create legal entities in Organization administration > Organizations > Legal entities.
- **Evidence**: Four legal entities: USMF (US), USSE (US Services), DEMF (Germany), GBMF (UK). Master: USMF.
- **Data Import Required**: Yes, LegalEntityEntity.

#### Chart of Accounts
- **Configuration**: General ledger > Chart of accounts > Accounts > Chart of accounts. Create shared chart with 7-digit main accounts.
- **Evidence**: Single global chart of accounts. Ranges: 1000000-1999999 Assets, 2000000-2999999 Liabilities, 3000000-3999999 Equity, 4000000-4999999 Revenue, 5000000-5999999 Cost of Sales, 6000000-6999999 Operating Expenses.
- **Data Import Required**: Yes, MainAccountEntity.

#### Financial Dimensions
- **Configuration**: General ledger > Chart of accounts > Dimensions > Financial dimensions. Create Department, Cost Center, Business Unit, Project.
- **Evidence**: Dimensions: Department (mandatory for P&L), Cost Center (mandatory for P&L), Business Unit (optional), Project (optional, for capital tracking). Volumes: Departments 32, Cost Centers 78, Business Units 6.
- **Data Import Required**: Yes, FinancialDimensionEntity.

#### Currencies and Exchange Rates
- **Configuration**: General ledger > Currencies > Currencies. Set up USD, EUR, GBP. General ledger > Currencies > Currency exchange rates. Import ECB rates monthly.
- **Evidence**: USMF/USSE: USD, DEMF: EUR, GBMF: GBP. Monthly revaluation at month-end.
- **Data Import Required**: Yes, CurrencyEntity, ExchangeRateEntity.

#### Fiscal Calendar
- **Configuration**: General ledger > Ledger setup > Fiscal calendars. Create calendar year Jan-Dec, 12 periods + 13 for adjustments.
- **Evidence**: Calendar fiscal year Jan-Dec, 12 periods + 13 for audit. Reopen by Finance Manager role.
- **Data Import Required**: No.

### Manage Budgets

- **Configuration**: Budgeting > Budget planning > Budget planning configuration. Set up budget models, codes, workflows.
- **Evidence**: TBC
- **Data Import Required**: TBC

### Manage Cash

- **Configuration**: Cash and bank management > Bank accounts > Bank accounts. Set up accounts, reconciliation.
- **Evidence**: TBC
- **Data Import Required**: TBC

### Record Financial Transactions

#### Posting Profiles
- **Configuration**: Accounts payable > Setup > Posting profiles. Accounts receivable > Setup > Posting profiles. Create by vendor/customer group.
- **Evidence**: Separate profiles by Vendor Group and Customer Group. One control account per group. Summary posting.
- **Data Import Required**: Yes, LedgerPostingProfileEntity.

#### Intercompany Accounting
- **Configuration**: General ledger > Ledger setup > Intercompany accounting. Enable, set up due-to/due-from.
- **Evidence**: Full intercompany enabled. Automated AP/AR. Due-to/due-from per pair. Eliminations external.
- **Data Import Required**: No.

#### General Ledger Journals
- **Configuration**: General ledger > Journal setup > Journal names. Create General, Accrual, Allocation, Intercompany journals.
- **Evidence**: Journals: General, Accrual, Allocation, Intercompany. Automated allocations monthly based on headcount.
- **Data Import Required**: Yes, JournalNameEntity.

### Close Financial Periods

- **Configuration**: General ledger > Period close > Financial period close. Set up workspace, checklists.
- **Evidence**: Target 4 business days. Use workspace. AP then AR then GL close.
- **Data Import Required**: No.

### Analyze Financial Performance

#### Financial Reporting
- **Configuration**: General ledger > Inquiries and reports > Financial reports. Set up Balance Sheet, Income Statement, Department P&L, Cash Flow.
- **Evidence**: Dynamics 365 Financial Reporting. Reports: Balance Sheet, Income Statement, Department P&L, Cash Flow.
- **Data Import Required**: No.

## Validation Scenarios

1. Post a journal entry with dimensions and verify posting to correct accounts.
2. Run intercompany transaction and verify due-to/due-from.
3. Close a period and verify reopen restrictions.
4. Generate financial reports and verify balances.

## Risks and Dependencies

- Dependency on legal entities created first.
- Risk of incorrect dimension setup affecting reporting.
- Dependency on master data import before transactions.

## Open Items and Clarifications

None. All decisions captured from transcript.

## Transcript Evidence Summary

- Files reviewed: Sample/Transcripts/Record _To_Report/Record_To_Report_Transcript.md
- Process areas covered: All R2R areas
- Confidence level: High

## Agent Handoff Payload (YAML — placeholders only)

```yaml
legal_entities:
  - name: USMF
    currency: USD
  - name: USSE
    currency: USD
  - name: DEMF
    currency: EUR
  - name: GBMF
    currency: GBP

chart_of_accounts:
  shared: true
  main_account_format: "7 digits"

financial_dimensions:
  - Department
  - Cost Center
  - Business Unit
  - Project

# Add more as needed
```

## Reference Documentation

- [Record to report business process areas](https://learn.microsoft.com/dynamics365/guidance/business-processes/record-to-report-areas)
- [Configure ledgers](https://learn.microsoft.com/dynamics365/finance/general-ledger/configure-ledger)
- [Plan your chart of accounts](https://learn.microsoft.com/dynamics365/finance/general-ledger/plan-chart-of-accounts)