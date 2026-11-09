'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const e = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/stage-A-final-two-questions-006.json');

test('fresh exact caller language is not silently treated as Swedish', () => {
  assert.equal(e.language.fresh_user_language, 'en-us');
  const user = e.current_reads.find(r => r.entity === 'SystemUsers');
  assert.deepEqual(user.rows, [{UserID: 'Ulrika.Bergstrom', Language: '', UserInfoLanguage: 'en-us'}]);
  assert.equal(e.language.exact_deployed_create_plus_both_translations_behavior_proved, false);
  assert.deepEqual(e.language.deployed_public_translation_route.required_editable_on_create_keys, ['ProductNumber', 'LanguageId']);
});

test('metadata and empty examples do not imply mandatory fields, optionality or default mechanisms', () => {
  for (const field of ['ProductDimensionGroupName', 'StorageDimensionGroupName']) {
    const d = e.dimension_timing[field];
    assert.equal(d.metadata_IsRequired, false);
    assert.equal(d.runtime_timing_A_B_C, 'UNRESOLVED');
    assert.equal(d.mandatory_at_shared_create_proved, false);
    assert.equal(d.optional_and_assignable_later_proved, false);
    assert.equal(d.proven_default_mechanism, false);
  }
  assert.equal(e.dimension_timing.final_Stage_A_group_blocker_selected, null);
  assert.equal(e.freeze.ready, false);
  assert.equal(e.freeze.canonical_execution_hash, null);
  assert.equal(e.freeze.approval_requested, false);
});

test('bounded assessment preserves exact candidates and denies mutation authority', () => {
  assert.equal(e.target.host, 'fment-standard.operations.eu.dynamics.com');
  assert.equal(e.target.companyId, 'MTO1');
  assert.equal(e.current_reads.length, 5);
  assert.equal(e.local_evidence_path.matching_successful_Standard_MTO1_create_payload_plus_readback_found, false);
  for (const key of ['nine_variant_tuples_unchanged_and_unfrozen', 'MTO_C_001_unchanged', 'category_optional_post_release', 'other48_parked', 'D0010_conversion_parked']) assert.equal(e.preserved[key], true);
  assert.equal(e.preserved.customer_history_repeated, false);
  for (const key of ['D365_writes', 'ADO_calls', 'mutation_probes', 'action_invocations', 'source_live_reads', 'DMF_operations', 'browser_business_execution', 'MTO_COLOR_MTOSTD_definition_searches']) assert.equal(e.controls[key], 0);
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  assert.equal(inventory.packages.find(p => p.package_id === 'MTO-PRD-MASTER-001').stage_A_freeze_ready, false);
});