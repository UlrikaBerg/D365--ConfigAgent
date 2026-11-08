'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const wavePath = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOFIFO-wave-002.json';
const preflightPath = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOFIFO-wave-002-preflight.json';
const wave = read(wavePath);
const preflight = read(preflightPath);
const request = read('Projects/MTO-Demo/Output/Approvals/Inventory/MTOFIFO-wave-002-execution-request.json');
function canonical(v) {
  if (Array.isArray(v)) return v.map(canonical);
  if (v !== null && typeof v === 'object') return Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])]));
  return v;
}
const digest = v => crypto.createHash('sha256').update(JSON.stringify(canonical(v)), 'utf8').digest('hex');

test('frozen two-record payload and preflight digests match exact pending approval', () => {
  assert.equal(digest(wave), request.canonical_sha256);
  assert.equal(digest(preflight), request.preflight_canonical_sha256);
  assert.equal(wave.wave_id, request.wave_id);
  assert.equal(wave.execution_rules.execution_authorized, false);
  assert.equal(request.execution_authorized, false);
  assert.equal(preflight.status, 'PASS_BOTH_EXACT_KEYS_ABSENT');
  assert.equal(preflight.company_id, 'MTO1');
});

test('all seven newly decided values and previously approved fields are exact', () => {
  const cost = wave.records[0].payload;
  assert.deepEqual(cost, {
    PolicyId: 'MTOFIFO', PolicyName: 'MTO demo stocked FIFO', IsStockedProduct: 'Yes', InventoryModel: 'FIFO',
    IsPhysicalInventoryPosted: 'Yes', IsFinancialInventoryPosted: 'Yes', IsFixedReceiptPriceUsed: 'No',
    IsUnitCostIncludingPhysicallyUpdatedInventory: 'No', WillProductReceiptProcessingAccrueLiability: 'Yes',
    WillSalesDeliveryProcessPostDeferredRevenue: 'No'
  });
  const inventory = wave.records[1].payload;
  assert.deepEqual(inventory, {
    PolicyId: 'MTOFIFO', IsNegativePhysicalInventoryAllowed: 'No', IsNegativeFinancialInventoryAllowed: 'No',
    DefaultSalesReservationMode: 'SalesDefault', IsPickingRequired: 'No', IsReceivingRequired: 'No',
    IsRegistrationRequired: 'No', IsDeductionRequired: 'No'
  });
  assert.deepEqual(wave.records.map(r => r.entity_set), ['CostFlowAssumptionPolicies', 'InventoryPolicies']);
});

test('fresh preflight binds both exact MTO1 keys and D061 transaction hold remains', () => {
  assert.deepEqual(preflight.results.map(r => r.natural_key), [
    {dataAreaId: 'MTO1', PolicyId: 'MTOFIFO'}, {dataAreaId: 'MTO1', PolicyId: 'MTOFIFO'}
  ]);
  assert.ok(preflight.results.every(r => r.rows.length === 0 && r.deeplink_host_company === 'Standard/MTO1'));
  assert.equal(request.d061_r2r_hard_transaction_hold.status, 'UNRESOLVED');
  assert.equal(request.d061_r2r_hard_transaction_hold.account_2450_approved, false);
  assert.equal(request.d061_r2r_hard_transaction_hold.transactional_use_authorized, false);
  assert.equal(wave.execution_rules.transactions_or_vouchers, false);
  assert.equal(wave.execution_rules.retry, false);
  assert.equal(wave.execution_rules.delete_or_compensation, false);
});

test('remaining-work inventory awaits exact execution approval and keeps MTOFIFO first', () => {
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  const p = inventory.packages.find(x => x.package_id === 'MTO-INV-POLICY-FOUNDATION');
  assert.equal(inventory.selected_next_blocker_package, p.package_id);
  assert.equal(p.status, 'AWAITING_EXACT_MTOFIFO_WAVE_002_EXECUTION_APPROVAL');
  assert.equal(p.canonical_payload_sha256, request.canonical_sha256);
  assert.equal(inventory.next_approval_reference, 'Projects/MTO-Demo/Output/Approvals/Inventory/MTOFIFO-wave-002-execution-request.json');
  assert.equal(inventory.new_D365_or_ADO_write_authority, false);
});
