# Electronic Documents and Payments — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No configuration was changed; no electronic documents, payments, or integration messages were run.

## Summary

The shared Business Document/e-invoicing parameter entity has one environment record in both systems. Its endpoint and tenant/client settings are environment-specific integration data and were not copied or reproduced in this comparison. Company-level electronic tax declaration setup and electronic payment layout components are empty in CMP/UB01. Neither company has electronic messages in the queried entity.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Business Document/e-invoicing environment record | One global environment configuration row | One global environment configuration row | Present in both; environment-specific connection details intentionally not copied or exposed |
| Electronic tax declaration parameters | No rows in UB01 | No rows in MTO1 | Match (empty) |
| Electronic messages | No rows | No rows | Match (empty) |
| Electronic payment types, ways, segments, instructions, document types, bank folders | No rows across queried setup entities | No evidence of setup copied; source baseline is empty | No source-backed layout setup to copy |

## Disposition

No implementation is needed from this CMP/UB01 baseline. Keep e-invoicing service endpoints and identity/authentication configuration environment-specific; never copy connection secrets or source endpoint values into MTO1. If e-invoicing or electronic payment layouts are later required, configure against the target service and target credentials, then validate separately. No messages, integrations, payments, or tests were run.
