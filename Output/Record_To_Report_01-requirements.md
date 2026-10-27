# Record-to-Report Requirements Extraction

**Source:** Sample/Transcripts/Record _To_Report/Record_To_Report_Transcript.md  
**Date Extracted:** 2026-04-11  
**Process Focus:** Record-to-Report (R2R)  

## Company Profile

- **Legal Name:** Fabrikam Industrial Services (Fictional)
- **Countries:** United States, Germany, United Kingdom
- **Industries:** Industrial Services
- **Go-Live Date:** Unknown (mentioned as "day one" but no specific date)

## Process Scope Evaluation

The transcript focuses exclusively on Record-to-Report (R2R) design decisions. Other end-to-end processes are not mentioned and are therefore marked as Unknown.

### Record-to-Report (R2R)
**Status:** In Scope  
**Business Outcomes:**
- Finalize Record-to-Report design decisions to directly drive Dynamics 365 Finance configuration without reopening decisions later
- Achieve a target financial period close of 4 business days
- Utilize Dynamics 365 Financial Period Close Workspace for formal checklist and task management
- Maintain SOX-aligned internal controls using standard D365 security roles

**Pain Points:**
- Risk of reopening design decisions if not finalized now
- Need for efficient close process to meet 4-day target

**Stakeholders:**
- Sarah Thompson — VP Finance (Client)
- Michael O’Neil — Corporate Controller (Client)
- Priya Desai — Accounting Operations Manager (Client)
- Daniel Wu — D365 Finance Solution Architect (Consultant)
- Emma Rodriguez — Senior Functional Consultant (Consultant)

**Configuration Domains:**
- **Legal Entities and Global Structure:** Four legal entities (USMF, USSE, DEMF, GBMF) with USMF as master
- **Chart of Accounts:** Single global chart with 7-digit main accounts, no segmented account strings, dimensions used instead
- **Financial Dimensions:** Four dimensions (Department, Cost Center, Business Unit, Project) with specific mandatory rules and volumes
- **Fiscal Calendar:** Calendar year January-December, 12 periods plus period 13 for adjustments, reopen by Finance Manager role
- **Posting Profiles:** Separate by Vendor/Customer Group, summary posting to control accounts
- **Currencies and Exchange Rates:** USD, EUR, GBP; monthly revaluation using ECB rates
- **Intercompany Accounting:** Full enabled with automated AP/AR and due-to/from accounts
- **General Ledger Journals:** General, Accrual, Allocation, Intercompany journals; automated allocations
- **Financial Period Close:** AP then AR then GL close sequence
- **Financial Reporting:** D365 Financial Reporting only; required reports: Balance Sheet, Income Statement, Department P&L, Cash Flow
- **Audit and Compliance:** Annual external audit, SOX controls via D365 roles
- **Data Migration:** Opening balances only, no historical transactions, dimensions validated before load

### Order-to-Cash (O2C)
**Status:** Unknown  
**Business Outcomes:** Unknown  
**Pain Points:** Unknown  
**Stakeholders:** Unknown  
**Configuration Domains:** Unknown  

### Procure-to-Pay (P2P)
**Status:** Unknown  
**Business Outcomes:** Unknown  
**Pain Points:** Unknown  
**Stakeholders:** Unknown  
**Configuration Domains:** Unknown  

### Inventory-to-Deliver (I2D)
**Status:** Unknown  
**Business Outcomes:** Unknown  
**Pain Points:** Unknown  
**Stakeholders:** Unknown  
**Configuration Domains:** Unknown  

## Configuration Domain Matrix

| Domain | Record-to-Report | Order-to-Cash | Procure-to-Pay | Inventory-to-Deliver |
|--------|------------------|---------------|---------------|---------------------|
| Legal Entities | Known | Unknown | Unknown | Unknown |
| Chart of Accounts | Known | Unknown | Unknown | Unknown |
| Financial Dimensions | Known | Unknown | Unknown | Unknown |
| Fiscal Calendar | Known | Unknown | Unknown | Unknown |
| Posting Profiles | Known | Unknown | Unknown | Unknown |
| Currencies | Known | Unknown | Unknown | Unknown |
| Intercompany | Known | Unknown | Unknown | Unknown |
| Journals | Known | Unknown | Unknown | Unknown |
| Period Close | Known | Unknown | Unknown | Unknown |
| Reporting | Known | Unknown | Unknown | Unknown |
| Audit/Compliance | Known | Unknown | Unknown | Unknown |
| Data Migration | Known | Unknown | Unknown | Unknown |

## Clarification Questions

### Company Profile
- What is the specific go-live date for the implementation?

### Process Scope
- What is the scope for Order-to-Cash in this phase (In Scope, Out of Scope, Future Phase)?
- What is the scope for Procure-to-Pay in this phase (In Scope, Out of Scope, Future Phase)?
- What is the scope for Inventory-to-Deliver in this phase (In Scope, Out of Scope, Future Phase)?

### Business Outcomes and Pain Points
- What are the key business outcomes for Order-to-Cash?
- What are the key business outcomes for Procure-to-Pay?
- What are the key business outcomes for Inventory-to-Deliver?
- What are the pain points for Order-to-Cash?
- What are the pain points for Procure-to-Pay?
- What are the pain points for Inventory-to-Deliver?

### Stakeholders
- Who are the key stakeholders for Order-to-Cash?
- Who are the key stakeholders for Procure-to-Pay?
- Who are the key stakeholders for Inventory-to-Deliver?

### Configuration Domains
- What are the configuration requirements for Order-to-Cash across all domains?
- What are the configuration requirements for Procure-to-Pay across all domains?
- What are the configuration requirements for Inventory-to-Deliver across all domains?