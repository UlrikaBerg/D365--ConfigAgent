# Landed Cost — Standard-Temp / MTO1 configuration log

**Reference:** CMP/UB01, read-only  
**Target:** Standard-Temp / MTO1  
**Scope:** Configuration only; no voyages, folios, shipping containers, purchase/transfer lines, costing, posting, or testing.

## Baseline and disposition

- CMP/UB01 Landed Cost is not activated (`Activate = No`). MTO1 is also not activated (`Activate = No`).
- The queried source parameters have no configured costing version, exchange-rate type, arrival journal, voyage status IDs, or journey template. Both environments have no shipping-container types or container records, and CMP/UB01 has no voyages.
- No configuration changes were needed for the activation baseline. The target remains inactive, matching source.
- No transaction entities were copied.

## Follow-up

- If Landed Cost is later enabled, decide prerequisite costing version, exchange-rate type, arrival journal and voyage-status/journey references first. Those are blank in the source and must not be invented for this copy exercise.
- No transactions, posting, testing, or UAT were run.
