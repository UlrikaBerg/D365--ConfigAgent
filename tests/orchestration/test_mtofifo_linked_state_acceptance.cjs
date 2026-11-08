'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const reconciliation = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOFIFO-linked-state-reconciliation-002.json');
const decision = read('Projects/MTO-Demo/Output/Approvals/Inventory/MTOFIFO-policy-decision-20261108-revision-1.json');

test('current linked MTOFIFO views exactly match revised policy and share RecId', () => {
  assert.equal(reconciliation.status, 'MTOFIFO_CONFIGURATION_COMPLETE_AND_RECONCILED_BY_ACCEPTED_DEPLOYED_LINKED_STATE');
  assert.equal(reconciliation.CostFlowAssumptionPolicies.RecId, 5637146076);
  assert.equal(reconciliation.InventoryPolicies.RecId, 5637146076);
  assert.equal(reconciliation.linkage_reconciliation.shared_RecId, true);
  assert.equal(reconciliation.CostFlowAssumptionPolicies.WillProductReceiptProcessingAccrueLiability, 'Yes');
  assert.equal(reconciliation.InventoryPolicies.IsNegativePhysicalInventoryAllowed, 'No');
  assert.equal(reconciliation.InventoryPolicies.IsNegativeFinancialInventoryAllowed, 'Yes');
  for (const [field, value] of Object.entries(decision.approved_values.InventoryPolicies)) {
    assert.equal(reconciliation.InventoryPolicies[field], value, field);
  }
  assert.equal(decision.status, 'APPROVED_POLICY_VALUES; DEPLOYED_LINKED_STATE_ACCEPTED_BY_RECONCILIATION; EXECUTION_NOT_AUTHORIZED');
});

test('wave002 rejected second create is preserved and was not retried; R2R hold remains', () => {
  assert.match(reconciliation.historical_wave002_execution.stage2_create, /REJECTED_RECORD_ALREADY_EXISTS/);
  assert.match(reconciliation.historical_wave002_execution['current-disposition'], /revision1/);
  assert.equal(reconciliation.new_writes_in_reconciliation, 0);
  assert.equal(reconciliation.retry_update_delete_compensation, 0);
  assert.equal(reconciliation.D061_R2R_BRIDGES.status, 'UNRESOLVED_HARD_TRANSACTION_HOLD');
  assert.equal(reconciliation.D061_R2R_BRIDGES.account_2450_approved, false);
  assert.equal(reconciliation.D061_R2R_BRIDGES.transactional_use_authorized, false);
});

test('MTOSTD remains unverified rather than missing and scope stays bounded', () => {
  const storage = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOSTD-read-surface-001.json');
  assert.equal(storage.classification, 'UNVERIFIED_NOT_MISSING');
  assert.equal(storage.no_exact_target_query_run, true);
  assert.equal(storage.mutations_or_actions, 0);
  assert.equal(storage.other_read_surface.open_attempts.length, 2);
  assert.ok(storage.other_read_surface.open_attempts.every(x => /No menu item found/.test(x.result)));
  const design = fs.readFileSync(path.join(root, 'Projects/MTO-Demo/Design/Inventory/inventory-design.yaml'), 'utf8');
  assert.match(design, /financial_negative_inventory: true/);
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  assert.equal(inventory.packages.find(x => x.package_id === 'MTO-INV-POLICY-FOUNDATION').component_states.MTOFIFO, 'COMPLETE_RECONCILED_BY_ACCEPTED_DEPLOYED_LINKED_STATE');
  assert.equal(inventory.packages.find(x => x.package_id === 'MTO-INV-POLICY-FOUNDATION').component_states.MTOSTD, 'UNVERIFIED_BOUNDED_READ_INTERFACE_NOT_MISSING');
  assert.deepEqual(reconciliation.scope.active_products, ['C0001', 'C0003', 'D0010']);
  assert.equal(reconciliation.scope.approved_variants, 9);
  assert.equal(reconciliation.scope.other48, 'PARKED');
  assert.equal(reconciliation.ado_calls, 0);
});
