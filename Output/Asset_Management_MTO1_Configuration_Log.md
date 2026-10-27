# Asset Management (EAM) — Standard-Temp / MTO1 configuration log

**Reference:** CMP/UB01, read-only  
**Target:** Standard-Temp / MTO1  
**Scope:** Configuration only; no work orders, maintenance requests, posting, or testing.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `9359` (Asset management parameters), `9377` (Asset types), `9380` (Asset lifecycle states), `9394` (Fault types), `9400` (Maintenance job types), `9408` (Work order lifecycle models), and `9410` (Work order lifecycle states). These items correspond to source-backed setup created and read back in MTO1. Other asset configuration deliverables remain unchecked where they depend on product/asset master data, workers, or additional lifecycle design. No Fixed Assets work items, work-item states, or other environment flags were changed.

## Completed and verified

- Copied five asset lifecycle states: Created, In maintenance, Installed, Out of service, Retired, including active and calendar-line behavior.
- Copied the Asset lifecycle model and its five ordered state rows.
- Copied the Work order lifecycle model, five lifecycle states and ordered model-state rows.
- Copied seven work-order types: CAPEX, CM, CORR, EMG, INSP, PM, WARR, including cost type, mandatory fault flags, and lifecycle model.
- Copied seven asset types: DETECTOR, EL_CAB, ELEV, FIRE, HVAC, PUMP, VENT.
- Copied five fault types: VENT_BELT, VENT_FAN, VENT_FILTER, VENT_NOISE, VENT_PRESS.
- Copied 22 maintenance job groups.
- Created the MTO1 Asset Management parameter row matching source values that were populated: product-language source Company, asset view Objects/Functional locations, and both work-order-to-request copy options No. Other source fields were blank.
- Re-read target entity data: copied asset types, work-order types, fault types, job groups, lifecycle states, and ordered lifecycle relations are present.

## Deferred dependencies

- Asset manufacturer/model rows were not copied: they depend on product/manufacturer master data not yet established in MTO1.
- Asset-specific priorities, maintenance plans, worker groups/members, and request types were not copied in this pass because their dependent assets, workers, or request lifecycle model setup needs a separate prerequisite review. CMP/UB01 had no worker groups. Workers are not to be copied yet.
- This confirms configuration presence only; no end-to-end testing or UAT was run.
