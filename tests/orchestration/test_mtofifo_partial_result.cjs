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

test('policy mismatch causes stop; no retry, compensation, transaction or further authority', () => {
  const mismatch = result.stage2_inventory_policy.reconciliation.mismatch_fields;
  assert.deepEqual(mismatch, [{field: 'IsNegativeFinancialInventoryAllowed', approved: 'No', observed: 'Yes'}]);
  assert.equal(result.counts.retries, 0);
  assert.equal(result.counts.deletes, 0);
  assert.equal(result.counts.compensations, 0);
  assert.equal(result.counts.transactions, 0);
  assert.equal(result.stop_disposition.includes('No retry'), true);
  assert.equal(result.d061_r2r_hold.account_2450_approved, false);
  assert.equal(result.d061_r2r_hold.transactional_use_authorized, false);
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  const p = inventory.packages.find(x => x.package_id === 'MTO-INV-POLICY-FOUNDATION');
  assert.equal(p.status, 'PARTIAL_TARGET_CONFIGURATION_CONFLICT_STAGE2_CREATE_REJECTED');
  assert.equal(p.execution_approval_consumed, true);
  assert.equal(inventory.next_approval_reference, null);
});
