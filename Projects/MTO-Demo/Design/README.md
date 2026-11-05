# Maintained MTO design

These documents retain design and policy definitions extracted from existing project material. They are not import payloads, approval records, deployment instructions, or statements about installed configuration. They do not change approved scope or authorize transactions, imports, or system changes.

## Definition ownership

| File | Owns |
|---|---|
| [Product/product-design.yaml](Product/product-design.yaml) | Active product identities, subtypes, explicit variant combinations, dimensions, categories and localization rules |
| [Inventory/inventory-design.yaml](Inventory/inventory-design.yaml) | Valuation, item-group assignments, storage/tracking, default site/warehouse, units and commercial-policy boundaries |
| [Parties/party-design.yaml](Parties/party-design.yaml) | Synthetic customer/vendor population, semantic mapping and privacy boundaries |
| [Finance/asset-leasing-design.yaml](Finance/asset-leasing-design.yaml) | Three synthetic GL-only lease scenarios and accounting boundaries |
| [Manufacturing/manufacturing-design.yaml](Manufacturing/manufacturing-design.yaml) | Two synthetic BOMs, shared route, resource-group and weekday-calendar designs |

Cross-domain references resolve only to files in this directory. `source_design_reference` contains artifact basenames for human traceability, not file dependencies. `decision_reference` identifies the recorded decision/checkpoint without embedding approval evidence. These definitions remain parseable and internally coherent without original profiles, approvals, inputs, reports, evidence, or runtime directories.

## Interpretation

- Product dimensions use the later recorded catalogue/model closure. Earlier foundation specifications are not independent competing defaults.
- Product subtype and inventory/make-buy role are distinct. Nonvariant Product does not imply purchased finished goods or invent a component procurement policy.
- Unknown or conflicting business values remain explicitly unresolved. No generated candidate is promoted to an approved value merely because it exists.
- Product text conflicts, unapproved descriptions, physical dimension-group field mappings, posting validation, tax applicability and pricing remain outside any assertion of complete configuration.
- `HELD` / `LATER` are durable policy dispositions, not execution progress. Inactive/unapproved BOM and route versions are intentional design boundaries, not runtime status.
- Scenario commencement dates and shift times are contract/calendar definitions, not approval timestamps.
- Existing generated and historical artifacts remain unchanged. No tools or project manifests are redirected to consume these new definitions automatically.