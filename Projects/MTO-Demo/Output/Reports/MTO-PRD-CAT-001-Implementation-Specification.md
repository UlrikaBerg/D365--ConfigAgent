# MTO-PRD-CAT-001 — MTO Product-Category Foundation Specification

**Project:** MTO-Demo  
**Target:** Standard implementation target / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED_WITH_IMPLEMENTATION_VALIDATION  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)

## Target readiness — bounded Standard/MTO1 reads

The active project and manifest resolve to MTO-Demo; the approved target is Standard/MTO1. Read-only metadata identifies `ProductCategoryHierarchies` (`EcoResProductCategoryHierarchyEntity`) keyed by `HierarchyName`, `ProductCategories` (`EcoResProductCategoryEntity`) keyed by `(ProductCategoryHierarchyName, CategoryName)`, and `ProductCategoryHierarchyRoles`, keyed by `(HierarchyRole, ProductCategoryHierarchyName)`.

The target exposes these hierarchy roles: `Procurement` (1), `Sales` (3), and `Commodity` (5). The bounded hierarchy read returned `Intrastat` (Commodity), `Procurment` (Procurement), and `Sales` (Sales). The target Sales hierarchy contained `Sales Category` and `Prepayments`; bounded name searches found no suitable computer-accessory or audio/speaker category. The Procurement matches `5250 Hire of computers`, `5251 Short-term hire of computers`, `5252 Leasing of computers`, and `5520 Repairs and maintenance of equipment, tools an computers` are service/lease/repair categories and are **not suitable product-category matches**. Exact target category-name checks for `Computers` and `Classic` returned no rows. No target hierarchy or category is selected for reuse as the approved MTO design.

These are bounded findings from exposed MTO1 product-category entities. Empty results do not prove global absence. A new customer-facing hierarchy's assignable role and target UI behavior must be confirmed at implementation preflight; the entity metadata supports a category hierarchy, category parent links, and the Sales role, but the exact setup workflow/assignment constraints have not been exercised.

## Minimum reusable MTO design

Subject to implementation preflight confirming a new hierarchy can use the appropriate product-categorization role, create one small reusable MTO hierarchy with a proposed Swedish presentation:

```text
Fellowmind-produkter
├── Datortillbehör
└── Ljudprodukter
```

The labels are proposed Swedish customer-facing category names. Keep the hierarchy reusable for future approved products. Do not copy or import source hierarchy branches. Do not create product-specific categories unless a separately reviewed functional requirement demonstrates they are needed. Do not invent category codes, identifiers, hierarchy-role assignment, or other target configuration values not established by this assessment.

## Product mappings and source lineage

| Product | Proposed MTO target category | Source category lineage (not the MTO target assignment) |
|---|---|---|
| C0001 keyboard | `Datortillbehör` | `Computers`; source hierarchy `Procurement - Office Supplies` |
| C0003 mouse | `Datortillbehör` | `Computers`; source hierarchy `Procurement - Office Supplies` |
| D0010 active speaker | `Ljudprodukter` | `Classic`; source engineering hierarchy |

Source values are retained as lineage supplied for planning. They are not selected target categories. Do not present source category/hierarchy identity as MTO configuration and do not copy unrelated Contoso business data.

## Reuse and idempotency rules

1. Immediately before a separately authorized write, verify Standard/MTO1 binding and inspect relevant hierarchy roles and target category records.
2. Reuse an existing category/hierarchy only if it is functionally and structurally compatible with this approved MTO design; names containing “computer” are insufficient evidence.
3. If the proposed MTO hierarchy/categories are absent and creation is separately authorized, create the shared hierarchy once, then create each shared category once. Reuse the two categories across their mapped products; do not create equivalents per product.
4. Before each create, check the exact hierarchy/category key. Reuse an exact compatible match; conflicting parent, role, name, or hierarchy identity routes to manual review. Never overwrite or silently repurpose an unrelated hierarchy.
5. Assign C0001/C0003 to `Datortillbehör` and D0010 to `Ljudprodukter` only after category/hierarchy ownership and role are validated.
6. Reruns must read back and reuse exact compatible records; no duplicate hierarchy or category creation.

## Failure and manual-review conditions

Route to manual review if the target company/host differs from Standard/MTO1; a candidate match is actually a procurement service, lease, or repair category; the Sales role is unsuitable or cannot be assigned to the proposed hierarchy; a category/hierarchy's parent or role conflicts with the approved design; an exact target identifier/code is required but remains unresolved; or post-write category-to-product readback/reconciliation fails. No target hierarchy/category creation or assignment is authorized by this specification.

## Validation and authority boundary

Read back hierarchy name and role, parent-child relationships, exact Swedish labels, category keys, and C0001/C0003/D0010 assignments. Reconcile source lineage separately from target category assignments and preserve the source references in project evidence.

`MTO-PRD-CAT-001` remains implementation `NOT_STARTED`; execution authorization remains `false`. The proposed structure is planning design only. It authorizes no D365 write, product/category creation, transaction, scope/build-state change, or Azure DevOps update.
