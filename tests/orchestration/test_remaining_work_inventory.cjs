'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const inventoryPath = 'Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json';
const inventory = JSON.parse(fs.readFileSync(path.join(root, inventoryPath), 'utf8'));
const packages = new Map(inventory.packages.map(p => [p.package_id, p]));

test('one manifest-linked inventory for the active project', () => {
  const selector = fs.readFileSync(path.join(root, 'active-project.yaml'), 'utf8');
  const manifest = fs.readFileSync(path.join(root, 'Projects/MTO-Demo/project.yaml'), 'utf8');
  assert.match(selector, /id: MTO-Demo/);
  assert.match(manifest, /remaining_work_inventory: Output\/Evidence\/Remaining-Work\/current-inventory\.json/);
  assert.equal(inventory.project_id, 'MTO-Demo');
  assert.equal(inventory.active_business_package, 'MTO-PRD-RELEASE-001');
});

test('every package retains required operating fields and valid evidence references', () => {
  assert.equal(packages.size, inventory.packages.length);
  assert.deepEqual([...new Set(inventory.packages.map(p => p.area))].sort(), ['A', 'B', 'C', 'D']);
  for (const p of inventory.packages) {
    for (const key of ['package_id', 'status', 'dependencies', 'latest_evidence', 'latest_checkpoint', 'next_autonomous_action', 'required_finanstant_approval', 'affected_ado_deliverables']) {
      assert.notEqual(p[key], undefined, `${p.package_id}: ${key}`);
    }
    for (const ref of p.latest_evidence) assert.ok(fs.existsSync(path.join(root, ref.split('#')[0])), ref);
    for (const dep of p.dependencies) assert.ok(packages.has(dep), `unknown dependency ${dep}`);
  }
});

test('hard dependency graph is acyclic; conversion scenario is not a circular release prerequisite', () => {
  const visiting = new Set(), complete = new Set();
  function visit(id) {
    assert.ok(!visiting.has(id), `dependency cycle at ${id}`);
    if (complete.has(id)) return;
    visiting.add(id);
    for (const dep of packages.get(id).dependencies) visit(dep);
    visiting.delete(id); complete.add(id);
  }
  for (const id of packages.keys()) visit(id);
  const release = packages.get('MTO-PRD-RELEASE-001');
  assert.ok(!release.dependencies.includes('MTO-PRD-D0010-UOM-CONV-001'));
  assert.ok(release.transaction_readiness_dependencies.includes('MTO-PRD-D0010-UOM-CONV-001'));
});

test('dependency-ready selection preserves pending approvals and chooses safe parallel work', () => {
  const selected = packages.get(inventory.selected_next_blocker_package);
  const pall = packages.get('MTO-PRD-UOM-001-PALL-FOUNDATION-002');
  if (inventory.active_product_execution_slice && inventory.as_of >= '2026-11-08') {
    assert.equal(selected.package_id, 'MTO-PRD-MASTER-001');
    assert.equal(selected.status, 'CATEGORY_DECOUPLED_PUBLIC_CONTRACT_PREPARED_DIMENSION_GATE_RETAINED');
    assert.equal(inventory.next_approval_reference, null);
    assert.equal(packages.get('MTO-PRD-DIM-001').status, 'UNVERIFIED_BOUNDED_TECHNICAL_BLOCKER');
    assert.match(packages.get('MTO-PRD-DIM-001').next_autonomous_action, /do not let it block independently productive work/);
  } else {
    assert.equal(selected.package_id, pall.package_id);
    assert.ok(['AWAITING_D365_EXECUTION_APPROVAL', 'BLOCKED_CREATE_REJECTED_PUBLIC_PROPERTY_MISMATCH'].includes(selected.status));
  }
  if (inventory.selection_readiness === 'READ_ONLY_CONTRACT_PREPARATION_NOT_DEPENDENCY_READY_EXECUTION') {
    assert.equal(inventory.next_approval_reference, null);
    assert.equal(inventory.new_D365_or_ADO_write_authority, false);
    assert.ok(selected.dependencies.some(id => packages.get(id).status !== 'COMPLETE'));
  } else {
    assert.ok(selected.dependencies.every(id => packages.get(id).status === 'COMPLETE'));
  }
  const autonomous = packages.get(inventory.next_autonomous_package);
  if (inventory.active_product_execution_slice) {
    if (inventory.as_of >= '2026-11-08') {
      assert.equal(autonomous.package_id, 'MTO-PRD-MASTER-001');
      assert.equal(autonomous.status, 'CATEGORY_DECOUPLED_PUBLIC_CONTRACT_PREPARED_DIMENSION_GATE_RETAINED');
      assert.match(inventory.current_remote_work_status, /MTOSTD\/MTO_COLOR remain bounded unverified\/not missing/);
      assert.match(inventory.next_blocker_action, /no export executed/);
    } else {
      assert.equal(autonomous.package_id, 'MTO-CV-044-PREPARATION');
      assert.equal(autonomous.status, 'PARALLEL_PREPARATION_MAPPING_BLOCKED');
    }
    assert.deepEqual(inventory.active_product_execution_slice.products, ['C0001', 'C0003', 'D0010']);
    assert.equal(inventory.active_product_execution_slice.approved_variant_count, 9);
    assert.equal(packages.get('MTO-FULL-CATALOGUE-PREPARATION').status, 'NAME_APPROVED_PARKED_NO_ACTIVE_PREPARATION');
  } else {
    assert.equal(autonomous.status, 'READY_READ_ONLY_WHILE_D365_APPROVAL_PENDING');
  }
  assert.ok(!/DMF|AUTHENTICATION|CLEANUP|FRAMEWORK/.test(autonomous.package_id));
  assert.equal(packages.get('MTO-PRD-COLOR-001').status, 'COMPLETE');
});

test('bounded MTOSTD DMF check is evidence-only and preserves the unverified classification', () => {
  const checkpointPath = path.join(root, 'Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/MTOSTD-bounded-dmf-check-002.json');
  const checkpoint = JSON.parse(fs.readFileSync(checkpointPath, 'utf8'));
  assert.equal(checkpoint.project_id, 'MTO-Demo');
  assert.equal(checkpoint.attempt_count, 1);
  assert.equal(checkpoint.existing_export_artifact_search.current_export_project_or_job_found, false);
  assert.equal(checkpoint.existing_export_artifact_search.current_execution_history_or_export_output_found, false);
  assert.equal(checkpoint.existing_host_export_capability.read_only_action_discovery.returned_actions.length, 0);
  assert.equal(checkpoint.export_action_invoked, false);
  assert.equal(checkpoint.export_request_prepared, false);
  assert.equal(checkpoint.classification, 'UNVERIFIED — BOUNDED TECHNICAL BLOCKER; NOT MISSING');
  assert.equal(checkpoint.next_dependency.package, 'MTO-RELEASE-R2R-TAX');
  assert.equal(checkpoint.protected_work.ado_writes, 0);
});

test('ADO and Golden copy gates grant no writes or inferred scope', () => {
  assert.equal(inventory.historical_inventory_is_scope, false);
  assert.equal(inventory.new_D365_or_ADO_write_authority, false);
  assert.equal(inventory.ado_update_queue.status, 'PREPARED_NOT_APPROVED_NOT_SENT');
  assert.equal(inventory.ado_update_queue.mutation_count, 0);
  for (const item of inventory.ado_update_queue.items) {
    assert.equal(item.proposed_state_or_scope_change, null);
    assert.equal(item.target_evidence_field, null);
  }
  assert.equal(inventory.golden_mto1_readiness_gate.status, 'NOT_PASSED');
  assert.equal(inventory.golden_mto1_readiness_gate.unknown_or_missing_gate, 'DENY_COPY');
  for (const destination of inventory.company_copy_matrix.destinations) {
    assert.equal(destination.variation_approval, false);
    assert.equal(destination.copy_authorized, false);
  }
});