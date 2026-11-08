'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const base = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/';
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const result = read(base + 'MTOFIFO-wave-002-execution-result-001.json');
const stage1 = read(base + 'MTOFIFO-wave-002-stage1-result.json');

test('MTOFIFO stage 1 is exact and stage 2 duplicate rejection is preserved', () => {
  assert.equal(result.overall_status, 'PARTIAL_CREATE_AND_READBACK_CONFLICT; STOPPED_AFTER_STAGE2_REJECTION');
  assert.equal(stage1.reconciliation.status, 'EXACT_MATCH');
  assert.equal(result.stage1_cost_flow.readback.RecId, result.stage2_inventory_policy.readback_after_rejection.RecId);
  assert.equal(result.stage2_inventory_policy.response.SuccessCount, 0);
  assert.equal(result.stage2_inventory_policy.response.FailureCount, 1);
  assert.match(result.stage2_inventory_policy.response.Errors[0].ErrorMessage, /record already exists/);
});

test('historical stage2 rejection is preserved; revised policy accepts exact linked state', () => {
  const mismatch = result.stage2_inventory_policy.reconciliation.mismatch_fields;
  assert.deepEqual(mismatch, [{field: 'IsNegativeFinancialInventoryAllowed', approved: 'No', observed: 'Yes'}]);
  assert.equal(result.counts.retries, 0);
  assert.equal(result.counts.deletes, 0);
  assert.equal(result.counts.compensations, 0);
  assert.equal(result.counts.transactions, 0);
  assert.equal(result.stop_disposition.includes('No retry'), true);
  assert.equal(result.d061_r2r_hold.account_2450_approved, false);
  assert.equal(result.d061_r2r_hold.transactional_use_authorized, false);
  const accepted = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOFIFO-linked-state-reconciliation-002.json');
  assert.equal(accepted.status, 'MTOFIFO_CONFIGURATION_COMPLETE_AND_RECONCILED_BY_ACCEPTED_DEPLOYED_LINKED_STATE');
  assert.equal(accepted.CostFlowAssumptionPolicies.RecId, accepted.InventoryPolicies.RecId);
  assert.equal(accepted.InventoryPolicies.IsNegativeFinancialInventoryAllowed, 'Yes');
  assert.equal(accepted.D061_R2R_BRIDGES.status, 'UNRESOLVED_HARD_TRANSACTION_HOLD');
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  const p = inventory.packages.find(x => x.package_id === 'MTO-INV-POLICY-FOUNDATION');
  assert.equal(p.status, 'MTOFIFO_COMPLETE_MTOSTD_UNVERIFIED_BOUNDED_DMF_BLOCKER');
  assert.equal(p.component_states.MTOFIFO, 'COMPLETE_RECONCILED_BY_ACCEPTED_DEPLOYED_LINKED_STATE');
  assert.equal(p.component_states.MTOSTD, 'UNVERIFIED_BOUNDED_READ_INTERFACE_NOT_MISSING');
  assert.equal(p.execution_approval_consumed, true);
  assert.equal(inventory.next_approval_reference, null);
  assert.equal(inventory.selected_next_blocker_package, 'MTO-PRD-CAT-001');
  assert.equal(inventory.next_autonomous_package, 'MTO-CV-044-PREPARATION');
});
