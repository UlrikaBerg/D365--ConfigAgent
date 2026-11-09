'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const e = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261109/swedish-context-stage-A-007.json');
const inv = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');

test('new authenticated Swedish context is caller and host bound, not a preferred-locale assumption', () => {
  assert.equal(e.context.returned.userId, 'Ulrika.Bergstrom');
  assert.equal(e.context.returned.language, 'sv');
  assert.equal(e.context.returned_DeepLink_host, 'fment-standard.operations.eu.dynamics.com');
  assert.equal(e.context.returned_DeepLink_company, 'MTO1');
  assert.equal(e.context.same_session_identity_metadata_and_host_read, true);
  assert.equal(e.context.user_language_changed_by_agent, false);
  assert.equal(e.Swedish_product_name_execution_context_blocker, 'RESOLVED');
  assert.deepEqual(e.primary_names, {C0001: 'Fellowmind ergonomiskt tangentbord', C0003: 'Fellowmind bågformad mus', D0010: 'Fellowmind aktiv högtalare'});
});

test('English preservation is deferred and not allowed to re-enter Stage A critical path', () => {
  assert.equal(e.en_US_ProductTranslations.disposition, 'PARKED_FOR_LATER');
  assert.equal(e.en_US_ProductTranslations.Stage_A_blocker, false);
  assert.equal(e.en_US_ProductTranslations.source_lineage_preserved, true);
  const master = inv.packages.find(p => p.package_id === 'MTO-PRD-MASTER-001');
  assert.equal(master.Swedish_name_execution_context_blocker, 'RESOLVED');
  assert.equal(master.en_US_translation_Stage_A_blocker, false);
  assert.equal(master.stage_A_freeze_ready, false);
});

test('no mandatory dimension or omission certification inferred from metadata/UI guidance', () => {
  const d = e.dimension_timing_assessment;
  for (const field of ['ProductDimensionGroupName', 'StorageDimensionGroupName']) {
    assert.equal(d[field].IsRequired_returned, false);
    assert.equal(d[field].deployed_create_omission_certified, false);
    assert.equal(d[field].proven_mandatory_stage, 'UNRESOLVED');
  }
  assert.equal(d.both_optional_for_Stage_A_proved, false);
  assert.equal(d.specific_group_mandatory_for_Stage_A_proved, null);
  assert.equal(e.freeze.canonical_execution_hash, null);
  assert.equal(e.freeze.approval_requested, false);
});

test('read-only identity action is distinguished from prohibited business mutation and parked scope retained', () => {
  for (const key of ['D365_business_writes', 'ADO_calls', 'mutation_probes', 'source_reads', 'group_definition_searches', 'customer_history_searches', 'DMF_operations']) assert.equal(e.controls[key], 0);
  assert.equal(e.controls.read_only_identity_action_invocations, 1);
  assert.equal(e.execution_authorized, false);
  assert.ok(Object.values(e.preserved).every(v => v === true));
  const tuples = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/nine-variant-tuples-prep-005.json');
  assert.equal(tuples.rows.length, 9);
  assert.equal(tuples.frozen, false);
});