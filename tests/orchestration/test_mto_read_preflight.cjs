'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const evidencePath = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/read-preflight-001.json';
const evidence = JSON.parse(fs.readFileSync(path.join(root, evidencePath), 'utf8'));

test('MTOFIFO classification is grounded in two exact verified Standard/MTO1 reads', () => {
  assert.equal(evidence.target.host, 'fment-standard.operations.eu.dynamics.com');
  assert.equal(evidence.target.company_id, 'MTO1');
  assert.equal(evidence.mtofifo.classification, 'CONFIRMED MISSING');
  for (const entity of ['CostFlowAssumptionPolicies', 'InventoryPolicies']) {
    assert.deepEqual(evidence.mtofifo[entity].rows, []);
    assert.match(evidence.mtofifo[entity].deeplink, /fment-standard\.operations\.eu\.dynamics\.com/);
    assert.match(evidence.mtofifo[entity].deeplink, /cmp=MTO1/);
    assert.deepEqual(evidence.mtofifo[entity].metadata.key, ['dataAreaId', 'PolicyId']);
  }
  assert.equal(evidence.mtofifo.write_wave_ready, false);
});

test('MTO-C-001 live key and all recorded requested dependency rows reconcile', () => {
  assert.deepEqual(evidence.mto_customer_MTO_C_001.fresh_exact_account_collision.rows, []);
  for (const key of ['CustomerGroups.DOM', 'Currencies.SEK', 'PaymentTerms.30D', 'CustomerPaymentMethods.TRANSFER', 'DeliveryTerms.DAP', 'DeliveryModesV2.TRUCK', 'TaxGroups.DOMC', 'AddressCountryRegions.SWE']) {
    assert.ok(evidence.mto_customer_MTO_C_001.live_dependencies[key].rows.length === 1, key);
  }
  assert.equal(evidence.mto_customer_MTO_C_001.candidate_disposition.includes('NOT READY'), true);
  assert.equal(evidence.mto_customer_MTO_C_001.write_wave_hash, null);
});

test('scope and mutation boundaries remain unchanged', () => {
  assert.deepEqual(evidence.scope.active_products, ['C0001', 'C0003', 'D0010']);
  assert.equal(evidence.scope.approved_variants, 9);
  assert.equal(evidence.scope.other48, 'PARKED_NO_PREPARATION_OR_CREATION');
  assert.equal(evidence.scope.MTO_COLOR, 'UNVERIFIED — BOUNDED TECHNICAL BLOCKER');
  assert.equal(evidence.mutations_or_actions, 0);
  assert.equal(evidence.ado_calls, 0);
});
