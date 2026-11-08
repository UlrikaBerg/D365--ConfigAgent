'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const base = 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/';
const e = read(base + 'three-master-stage-contract-005.json');
const tuples = read(base + 'nine-variant-tuples-prep-005.json');
const candidate = read(base + 'customer-MTO-C-001-candidate.json');

test('all original eight fields classified with no invented mandatory dimension rule', () => {
  const original = read(base + 'category-decoupled-product-contract-004.json').local_category_free_master_candidates.rows;
  const fields = new Map(e.Stage_A.fields_same_classification_for_all_three.map(f => [f.field, f]));
  assert.equal(fields.size, 8);
  for (const row of original) assert.deepEqual(Object.keys(row).sort(), [...fields.keys()].sort());
  assert.deepEqual(e.Stage_A.documented_mandatory_identity_fields, ['ProductNumber', 'ProductType', 'ProductSubType']);
  for (const f of e.Stage_A.documented_mandatory_identity_fields) assert.equal(fields.get(f).classification, 'REQUIRED AND VERIFIED');
  assert.equal(fields.get('ProductName').classification, 'UNRESOLVED CONTRACT FIELD');
  assert.equal(fields.get('ProductDimensionGroupName').classification, 'UNRESOLVED CONTRACT FIELD');
  assert.equal(fields.get('ProductColorGroupId').classification, 'VERIFIED EXISTING REFERENCE');
  assert.equal(e.Stage_A.conditional_mandatory_dimension_rule.MTO_COLOR_proved_mandatory_for_Stage_A_by_metadata, false);
  assert.equal(e.Stage_A.conditional_mandatory_dimension_rule.MTOSTD_proved_mandatory_for_Stage_A_by_metadata, false);
  assert.equal(e.Stage_A.conditional_mandatory_dimension_rule.safe_omission_proved_for_Stage_A, false);
  assert.equal(e.Stage_A.conditional_mandatory_dimension_rule.alternative_MTO_COLOR_or_MTOSTD_attempt_count, 0);
});

test('approved names and explicit translation route preserve lineage without a culture assumption', () => {
  assert.deepEqual(e.products.map(p => p.ProductNumber), ['C0001', 'C0003', 'D0010']);
  assert.deepEqual(e.products.map(p => p.approved_swedish), ['Fellowmind ergonomiskt tangentbord', 'Fellowmind bågformad mus', 'Fellowmind aktiv högtalare']);
  assert.deepEqual(e.products.map(p => p.preserved_en_US), ['Microsoft Natural Keyboard Elite', 'Microsoft Arc Mouse', 'Active speaker']);
  assert.equal(e.products[1].source_en_US, 'Microsoft Arc™ Mouse');
  assert.deepEqual(e.Stage_A.translation_contract.required_editable_on_create_keys, ['ProductNumber', 'LanguageId']);
  assert.equal(e.Stage_A.translation_contract.create_behavior_and_language_acceptance_certified, false);
  assert.equal(e.Stage_A.frozen_payload, false);
  assert.equal(e.Stage_A.execution_hash, null);
  assert.equal(e.Stage_A.wave_approval_requested, false);
});

test('exact nine natural tuples prepared without generated identifiers or premature freeze', () => {
  assert.equal(tuples.rows.length, 9);
  assert.equal(new Set(tuples.rows.map(r => JSON.stringify(r))).size, 9);
  for (const p of e.products) {
    assert.deepEqual(tuples.rows.filter(r => r.ProductMasterNumber === p.ProductNumber).map(r => r.ProductColorId), p.colors);
  }
  for (const row of tuples.rows) {
    assert.equal(Object.keys(row).length, 6);
    for (const f of ['ProductConfigurationId', 'ProductSizeId', 'ProductStyleId', 'ProductVersionId']) assert.equal(row[f], '');
  }
  assert.equal(tuples.frozen, false);
  assert.equal(tuples.execution_hash, null);
  assert.equal(e.Stage_B.number_generation_when_omitted_certified, false);
  assert.equal(e.Stage_C.Released_product_creation_V2_OData_writability_assumed, false);
  assert.deepEqual(e.Stage_C.tax_values_supplied, []);
  assert.deepEqual(e.Stage_D.target_owned_read_only, ['InventDimId', 'ProductVariantNumber']);
});

test('unchanged customer has all fifteen fields checked, eight current references and no guessed generated identity', () => {
  const c = e.customer_parallel;
  assert.equal(c.payload_unchanged, true);
  assert.equal(c.field_checks.length, 15);
  for (const check of c.field_checks) {
    assert.equal(candidate.target_payload_candidate[check.field].length, check.length);
    assert.ok(check.length <= check.max);
  }
  assert.equal(c.references.length, 8);
  assert.equal(c.all_eight_reference_discovery_metadata_and_reads_current_same_Standard_MTO1_session, true);
  assert.deepEqual(c.key_rows, []);
  assert.equal(c.generated_identity_capture.submit_generated_ids, false);
  assert.equal(c.history_search_repeated, false);
  assert.equal(c.execution_hash, null);
});

test('PREP controls preserve parked scope and no mutation/action/DMF permission is consumed', () => {
  for (const field of ['business_mutations', 'action_invocations', 'ADO_calls', 'source_live_reads', 'category_preparation', 'MTO_COLOR_MTOSTD_broad_searches', 'customer_history_repeats', 'DMF_investigation', 'other48_prepared']) assert.equal(e.controls[field], 0, field);
  assert.equal(e.controls.D0010_conversion_prepared, false);
  assert.equal(e.controls.excluded336_modified, false);
  assert.equal(e.execution_authorized, false);
});