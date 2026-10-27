# Azure DevOps — Leave and Absence scope update

**Date:** 2026-10-27  
**Organization:** FellowmindSweden  
**Project:** Enterprise internal template (`8428407c-800e-41a5-a57a-908dddd88c13`)

## Changes made

Set `MSBPC.scope` to `30 - Out of scope` and the work item type's out-of-scope flag to true for 36 Leave and Absence-related items. No state, title, hierarchy, assignment, or unrelated project items were changed.

- **Processes:** 14248, 14252, 14268
- **Scenarios:** 12848, 14115, 14255, 14257, 14258, 14259, 14260, 14261, 14270, 14273, 14274, 14276
- **Configuration / workflow / jobs:** 7254, 7260, 7261, 7262, 7263, 7264, 7265, 7266, 7267, 7268, 7271, 7273, 7314, 7768, 7771
- **Documentation deliverables:** 7335, 7336, 7337, 7338, 7339, 7594

For Configuration and Documentation items, the project field labeled **Out of scope** is `Custom.Inscope`; it was set to true. For Processes, Scenarios, Workflow, and Jobs, `Custom.Outofscope` was set to true.

## Process area intentionally unchanged

Process area **14155 — Manage time and attendance** was not marked out of scope because it also contains unrelated processes: **Manage shifts**, **Record employee time**, **Request travel**, and **Manage employee travel**. Marking that parent out of scope would broaden the requested Leave and Absence exclusion to those areas. The three Leave and Absence-related processes beneath it are marked out of scope as listed above.

## Verification

Read back all 36 updated items after the write. Each returned `MSBPC.scope = 30 - Out of scope`, the appropriate boolean flag set to `true`, and revision 2. No other Azure DevOps project was queried or modified.
