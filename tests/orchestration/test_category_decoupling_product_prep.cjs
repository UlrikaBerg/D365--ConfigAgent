'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const crypto = require('node:crypto');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const text = p => fs.readFileSync(path.join(root, p), 'utf8');
const read = p => JSON.parse(text(p));
const e = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/category-decoupled-product-contract-004.json');
const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
const packages = new Map(inventory.packages.map(p => [p.package_id, p]));
const scope = text('Projects/MTO-Demo/scope.yaml').replace(/\r\n/g, '\n');
function scopeBlock(id) {
  const start = scope.indexOf(`    - scope_id: ${id}\n`);
  assert.ok(start >= 0, id);
  const end = scope.indexOf('    - scope_id:', start + 1);
  return scope.slice(start, end < 0 ? undefined : end);
}

test('category is parked future classification with exact mapping and no current hard edges', () => {
  assert.equal(e.category_disposition.classification, 'PARKED — OPTIONAL POST-RELEASE CLASSIFICATION FOUNDATION');
  assert.equal(e.category_disposition.category_hierarchy_role_root_translation_assignment_write_preparation, false);
  const category = scopeBlock('MTO-PRD-CAT-001');
  assert.match(category, /status: FUTURE/);
  assert.match(category, /execution_status: DEFERRED/);
  assert.match(category, /current_preparation_authorized: false/);
  assert.deepEqual(e.category_disposition.future_mapping, {
    C0001: {hierarchy: 'Products', category: 'Datortillbehör'},
    C0003: {hierarchy: 'Products', category: 'Datortillbehör'},
    D0010: {hierarchy: 'Products', category: 'Ljud & högtalare'}
  });
  for (const id of ['MTO-PRD-MASTER-001', 'MTO-PRD-RELEASE-001', 'MTO-PRD-READBACK-001']) {
    const block = scopeBlock(id);
    const dependencies = block.split('      dependencies:')[1].split(/\n      \w/)[0];
    assert.doesNotMatch(dependencies, /MTO-PRD-CAT-001/, id);
  }
  for (const p of inventory.packages) assert.ok(!p.dependencies.includes('MTO-PRD-CAT-001'), p.package_id);
  assert.equal(packages.get('MTO-PRD-CAT-001').status, 'PARKED_OPTIONAL_POST_RELEASE_CLASSIFICATION_FOUNDATION');
  const design = text('Projects/MTO-Demo/Design/Product/product-design.yaml');
  assert.match(design, /optional_post_release_domains: \[categories\]/);
  const domains = design.match(/prerequisite_domains: \[(.*)\]/)[1].split(',').map(s => s.trim());
  assert.ok(!domains.includes('categories'));
});

test('product public-contract differences are explicit and category-free candidates do not claim execution readiness', () => {
  assert.equal(e.target_identity.verified_host, 'fment-standard.operations.eu.dynamics.com');
  assert.equal(e.product_contract.ProductsV2.ProductSubType.IsEditableOnCreate, true);
  assert.equal(e.product_contract.ProductsV2.VariantConfigurationTechnology.IsEditableOnCreate, true);
  assert.equal(e.product_contract.ProductMasters.ProductSubType_property_present, false);
  assert.equal(e.product_contract.successful_create_and_default_contract_certified, false);
  assert.ok(e.fresh_product_reads.every(r => r.rows.length === 0 && r.companyId === 'MTO1'));
  const candidates = e.local_category_free_master_candidates;
  assert.deepEqual(candidates.rows.map(r => r.ProductNumber), ['C0001', 'C0003', 'D0010']);
  for (const row of candidates.rows) {
    assert.equal(Object.keys(row).length, 8);
    assert.equal(row.ProductType, 'Item');
    assert.equal(row.ProductSubType, 'ProductMaster');
    assert.equal(row.VariantConfigurationTechnology, 'PredefinedVariants');
    assert.equal(row.IsAutomaticVariantGenerationEnabled, 'No');
    assert.equal(row.ProductDimensionGroupName, 'MTO_COLOR');
    assert.equal(row.ProductColorGroupId, 'MTOCOLOR');
    assert.ok(row.ProductName.length <= 60);
    assert.ok(Object.keys(row).every(k => !/category|recid/i.test(k)));
  }
  assert.equal(candidates.execution_hash, null);
  assert.equal(candidates.ready_for_separate_approval, false);
  assert.equal(inventory.selection_readiness, 'READ_ONLY_CONTRACT_PREPARATION_NOT_DEPENDENCY_READY_EXECUTION');
});

test('one bounded target history path found no qualifying result and locked customer bytes remain unchanged', () => {
  const h = e.customer_history_check;
  assert.equal(h.attempt_count, 1);
  assert.equal(h.qualifying_successful_payload_plus_generated_relationship_readback_found, false);
  assert.equal(h.classification, 'UNVERIFIED — BOUNDED TECHNICAL BLOCKER');
  assert.equal(h.repeat_search, false);
  assert.equal(h.source_records_used_as_target_execution_proof, false);
  assert.deepEqual(h.retained_verified_existing_references, ['DOM', 'SEK', '30D', 'TRANSFER', 'DAP', 'TRUCK', 'DOMC', 'SWE']);
  const bytes = fs.readFileSync(path.join(root, h.candidate_reference));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), h.candidate_file_sha256);
  assert.equal(h.customer_reference_or_key_refresh_performed_this_checkpoint, false);
  assert.equal(packages.get('MTO-CV-044-PREPARATION').tax_hold_blocks_technical_PREP, false);
});

test('no classification preparation, mutation, source access, infrastructure or parked-product work occurred', () => {
  for (const key of ['D365_business_writes', 'ADO_calls', 'mutation_probes', 'DMF_submissions', 'source_reads', 'MTOSTD_or_MTO_COLOR_searches', 'category_write_candidates_prepared', 'other48_prepared']) assert.equal(e.controls[key], 0, key);
  for (const key of ['infrastructure_restoration', 'browser_business_execution', 'D0010_conversion_prepared', 'excluded336_files_modified']) assert.equal(e.controls[key], false, key);
  assert.equal(e.execution_authority, false);
  assert.equal(inventory.current_D061_preparation_directions_unresolved, 0);
  assert.equal(inventory.golden_mto1_readiness_gate.status, 'NOT_PASSED');
});