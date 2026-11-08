'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const base = 'Projects/MTO-Demo/Output/Evidence/Pall-Proven-Contract-20261107/';
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const wave = read(base + 'frozen-wave.json');
const evidence = read(base + 'contract-and-preflight.json');
const approval = read('Projects/MTO-Demo/Output/Approvals/Products/MTO-PRD-UOM-001-PALL-003-execution-request.json');
function canonical(v) {
  if (Array.isArray(v)) return v.map(canonical);
  if (v !== null && typeof v === 'object') return Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])]));
  return v;
}
const digest = v => crypto.createHash('sha256').update(JSON.stringify(canonical(v)), 'utf8').digest('hex');

test('new wave and evidence are exactly bound to pending approval', () => {
  assert.equal(digest(wave), approval.canonical_sha256);
  assert.equal(digest(evidence), approval.contract_and_preflight_canonical_sha256);
  assert.equal(wave.wave_id, 'MTO-PRD-UOM-001-PALL-FOUNDATION-003');
  assert.equal(approval.wave_id, wave.wave_id);
  assert.equal(approval.execution_authorized, false);
  assert.equal(wave.execution_authorization, false);
  assert.equal(evidence.remote_mutation_calls, 0);
});

test('unit uses exactly proven st field set and only intended changes', () => {
  const before = evidence.proven_unit_evidence.payload;
  const after = wave.records[0].payload;
  assert.deepEqual(Object.keys(after).sort(), Object.keys(before).sort());
  assert.deepEqual(after, {...before, UnitSymbol: 'pall', UnitDescription: 'pall', IsBaseUnit: 'No'});
  assert.ok(!Object.hasOwn(after, 'DescriptionLanguageId'));
  const bytes = fs.readFileSync(path.join(root, evidence.proven_unit_evidence.path));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), evidence.proven_unit_evidence.raw_file_sha256);
});

test('translation is separate and no conversion or extra record included', () => {
  assert.equal(wave.record_count, 2);
  assert.equal(wave.records.length, 2);
  assert.deepEqual(wave.records[1].payload, {UnitSymbol: 'pall', LanguageId: 'en-US', TranslatedDescription: 'Pallets'});
  assert.deepEqual(wave.records.map(r => r.entity_set), ['UnitsOfMeasure', 'UnitOfMeasureTranslations']);
  assert.equal(evidence.current_target_reference.readable_translation.TranslatedDescription, 'Styck');
});

test('fresh absence evidence and exact sequential fail-stop gates preserved', () => {
  assert.deepEqual(evidence.preflight.unit_rows, []);
  assert.deepEqual(evidence.preflight.translation_rows, []);
  assert.equal(evidence.preflight.company_id, 'MTO1');
  assert.equal(wave.target.company_id, 'MTO1');
  assert.equal(wave.execution_rules.maximum_create_calls, 2);
  assert.equal(wave.execution_rules.persist_response_and_exact_readback_before_next_create, true);
  assert.equal(wave.execution_rules.refresh_identity_host_company_and_exact_key_preflight_before_execution, true);
  for (const flag of ['retry', 'delete_or_compensate', 'field_removal_and_retry', 'source_writes', 'ado_writes']) assert.equal(wave.execution_rules[flag], false);
  assert.match(wave.execution_rules.unit_gate, /DescriptionLanguageId=sv/);
});

test('inventory points to replacement without invalidating original rejection history', () => {
  const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
  const p = inventory.packages.find(p => p.package_id === 'MTO-PRD-UOM-001-PALL-FOUNDATION-002');
  assert.equal(p.replacement_wave_id, wave.wave_id);
  assert.equal(p.replacement_canonical_sha256, approval.canonical_sha256);
  assert.ok(['AWAITING_D365_EXECUTION_APPROVAL', 'COMPLETE'].includes(p.status));
  assert.match(p.prior_wave_disposition, /approval consumed/);
  if (p.status === 'COMPLETE') {
    assert.equal(inventory.next_approval_reference, 'Projects/MTO-Demo/Output/Approvals/Inventory/MTOFIFO-wave-002-execution-request.json');
    const result = read(base + 'execution-result-001.json');
    assert.equal(result.canonical_sha256, approval.canonical_sha256);
    assert.equal(result.status, 'COMPLETE_EXACT_TWO_RECORD_RECONCILIATION');
    assert.equal(result.approval_consumed, true);
    assert.equal(result.counts.create_calls, 2);
    assert.equal(result.counts.successes, 2);
    assert.equal(result.counts.failures, 0);
    const unit = read(base + 'stage1-unit-result-001.json');
    assert.equal(unit.stage2_gate_passed, true);
    assert.equal(unit.translation_not_submitted_at_persistence, true);
    assert.equal(result.final_readback.unit.DescriptionLanguageId, 'sv');
    assert.equal(result.final_readback.translation.TranslatedDescription, 'Pallets');
    assert.equal(result.next_write_authority, false);
  } else {
    assert.equal(inventory.next_approval_reference, 'Projects/MTO-Demo/Output/Approvals/Products/MTO-PRD-UOM-001-PALL-003-execution-request.json');
  }
});