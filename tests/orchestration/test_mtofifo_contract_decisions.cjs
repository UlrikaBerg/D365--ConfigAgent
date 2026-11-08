'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const evidencePath = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOFIFO-contract-decision-table.json';
const e = JSON.parse(fs.readFileSync(path.join(root, evidencePath), 'utf8'));

test('seven unsettled policy fields remain decisions; approved values and existing reference stay distinct', () => {
  assert.equal(e.field_decisions.length, 7);
  assert.equal(e.contract_findings.CostFlowAssumptionPolicies.metadata_explicitly_required[0], 'PolicyId');
  assert.equal(e.contract_findings.InventoryPolicies.metadata_explicitly_required[0], 'PolicyId');
  assert.equal(e.contract_findings.no_mutations_or_actions, true);
  for (const d of e.field_decisions) {
    assert.equal(d.metadata_required_status, 'NOT_MARKED_REQUIRED');
    assert.equal(d.omission_default_verified, false);
    assert.equal(d.decision_needed, true);
    assert.ok(d.target_reference);
    assert.ok(d.operational_consequence);
    assert.ok(d.recommended_value);
  }
  assert.equal(e.resolved_without_reapproval[0].candidate_value, 'SalesDefault');
  assert.equal(e.live_reference['InventoryPolicies.FIFO'].IsNegativeFinancialInventoryAllowed, 'Yes');
  assert.equal(e.approved_values_preserved_without_reopening.InventoryPolicies.IsNegativeFinancialInventoryAllowed, 'No');
  assert.equal(e.approval_status, 'BUSINESS_DECISIONS_REQUIRED; NO_PAYLOAD_FROZEN; NO_HASH; NO_EXECUTION_APPROVAL_REQUESTED');
});

test('MTO-C-001 reference closure is recorded without rebuilding candidate or claiming readiness', () => {
  const c = e.MTO_C_001_parallel_gate;
  assert.equal(c.candidate_rebuilt_or_renamed, false);
  assert.match(c.exact_key_preflight, /zero/);
  assert.match(c.MTO_CV_SHARED_044_applicability, /neither referenced/);
  assert.match(c.MTO_CV_SHARED_044_applicability, /manifest dependency remains unchanged/);
  assert.match(c.system_language_sv, /UNRESOLVED/);
  assert.match(c.CustomersV3_create_and_generated_party_location_semantics, /UNRESOLVED/);
  assert.match(c.disposition, /Not ready/);
});
