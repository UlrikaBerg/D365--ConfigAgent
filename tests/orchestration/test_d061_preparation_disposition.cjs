'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const root = path.resolve(__dirname, '../..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const approval = read('Projects/MTO-Demo/Output/Approvals/D061-Preparation-Disposition-20261108.json');
const evidence = read('Projects/MTO-Demo/Output/Evidence/Work-Cycle-20261108/D061-post-disposition-prep-003.json');
const inventory = read('Projects/MTO-Demo/Output/Evidence/Remaining-Work/current-inventory.json');
const decisions = new Map(approval.decisions.map(d => [d.id, d]));

test('four current human preparation dispositions supersede review status, not historical evidence or execution gates', () => {
  assert.equal(approval.project_id, 'MTO-Demo');
  assert.equal(decisions.size, 4);
  assert.deepEqual(approval.decisions.map(d => d.disposition), ['APPROVE', 'APPROVE WITH HARD HOLD', 'APPROVE WITH TAX HOLD', 'APPROVE WITH EXPLICIT HOLDS']);
  assert.ok(approval.decisions.every(d => d.preparation_direction_settled));
  assert.equal(approval.execution_authority, false);
  assert.equal(approval.state_promotions_from_approval_alone, 0);
  const historical = read('Projects/MTO-Demo/Output/Reports/Decision-Packs-061/decisions.json');
  assert.ok(historical.decisions.every(d => d.status === 'UNRESOLVED'));
  assert.equal(inventory.current_D061_preparation_directions_unresolved, 0);
  assert.equal(inventory.next_business_decision_reference, null);
});

test('approved group-bounded accounting direction preserves shared All and transaction hold', () => {
  const d = decisions.get('D061-R2R-BRIDGES');
  assert.deepEqual(d.purchase_receipt_bridges, {'300': ['1419', '1410'], '500': ['1440', '1450']});
  assert.equal(d.uninvoiced_expenditure_clearing, '4940');
  assert.deepEqual(d.invoice_expenditure_roles, ['4960', '4950']);
  assert.deepEqual(d.group_bounded_purchase_accrual_liability_nomination, {'300': '2993', '500': '2993'});
  assert.equal(d['2450_for_MTO_goods_purchase_accrual'], 'DO_NOT_USE');
  assert.equal(d.shared_All_selector_change_authorized, false);
  assert.deepEqual(d.delivered_inventory_asset, {'100': '1450', '500': '1450'});
  assert.deepEqual(d.invoiced_inventory_issue, {'500': '1450'});
  assert.equal(d.temporary_delivered_COGS, '1419');
  assert.equal(d.final_COGS, '4950');
  assert.equal(d.revenue, '3000');
  assert.equal(d.transaction_hold.status, 'HELD');
  assert.equal(d.transaction_hold.release_requires_bounded_read_only_evidence.length, 5);
  assert.equal(d.transaction_hold.voucher_execution_authorized, false);
});

test('manufacturing and tax holds neither invent values nor block technical purchased-product and party preparation', () => {
  const m = decisions.get('D061-R2R-MANUFACTURING');
  assert.equal(m.proposed_resource_WIP_account, '1440');
  assert.equal(m.absorbed_cost_offset, null);
  assert.equal(m.valuation_rate, null);
  assert.equal(m.invent_copy_or_zero_fill_rate, false);
  assert.equal(m.blocks_current_purchased_finished_slice, false);
  const t = decisions.get('D061-TAX-DOMESTIC-EU');
  assert.deepEqual(t.validation_candidates_only, ['DOM01', 'EUG01']);
  assert.equal(t.rates_registrations_reverse_charge_zero_rating_exemptions_commercial_use_approved, false);
  const x = decisions.get('D061-TAX-IMPORT-EXPORT-EXCEPTIONS');
  assert.equal(x.validation_candidate_only, 'IMG01');
  assert.equal(x.G00_EXG00_substitution, false);
  assert.deepEqual(Object.keys(x.held).sort(), ['MTO-V-O003', 'MTO-V-O004', 'export_commercial_use']);
  assert.equal(inventory.manufacturing_hold_blocks_current_purchased_finished_slice, false);
  assert.equal(inventory.commercial_tax_hold_blocks_technical_party_PREP, false);
});

test('bounded customer/category reads are current observations, not deployed create certification', () => {
  assert.equal(evidence.target_identity.verified_deeplink_host, 'fment-standard.operations.eu.dynamics.com');
  assert.equal(evidence.target_identity.verified_deeplink_company, 'MTO1');
  assert.equal(evidence.fresh_reads.length, 5);
  assert.ok(evidence.fresh_reads.every(r => r.rows.length === 0 && r.companyId === 'MTO1'));
  assert.equal(evidence.customer_PREP.live_contract.PartyNumber.IsEditableOnCreate, true);
  assert.equal(evidence.customer_PREP.live_contract.CDSParty_relationship.does_not_prove_generation_when_omitted, true);
  assert.equal(evidence.customer_PREP.live_contract.all_documented_required_fields_present_in_candidate, true);
  assert.equal(evidence.customer_PREP.parent_applicability.whole_parent_completion_is_candidate_dependency, false);
  assert.equal(evidence.customer_PREP.ready_for_separate_execution_approval, false);
  assert.equal(evidence.category_PREP.ready_for_separate_execution_approval, false);
  assert.equal(evidence.category_PREP.live_contract.role.role_selected, null);
  assert.equal(evidence.customer_PREP.language.HCM_LanguageCodes_used_as_system_readiness, false);
  assert.equal(evidence.current_policy_directions_unresolved, 0);
});

test('no mutation, source read, dimension loop, expanded products or conversion preparation occurred', () => {
  for (const field of ['source_reads', 'source_writes', 'target_business_writes', 'mutation_probes', 'ADO_calls', 'transactions', 'DMF_submissions', 'exports', 'MTOSTD_searches', 'MTO_COLOR_searches', 'other48_prepared']) {
    assert.equal(evidence.controls[field], 0, field);
  }
  assert.equal(evidence.controls.D0010_conversion_prepared, false);
  assert.equal(evidence.customer_PREP.candidate_payload_unchanged, true);
  assert.deepEqual(approval.product_PREP.products, ['C0001', 'C0003', 'D0010']);
  assert.equal(approval.product_PREP.variant_count, 9);
});