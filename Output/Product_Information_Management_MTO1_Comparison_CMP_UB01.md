# Product Information Management — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Baseline comparison only. No products, product variants, categories, or product assignments were copied.

## Summary

Product master data is a major gap between the environments. UB01 has 122 product masters and 152 released products; MTO1 has none in either entity. The environments also differ in category hierarchies and assignments.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Product masters | 122 | 0 | Source product master data not present in target |
| Released products | 152 | 0 | No released products in target; item-dependent WMS/production work remains gated |
| Product category hierarchies (global) | Intrastat, MPTEST, Procurement, Sales, Skapa Beställning | Procurment, Sales | Target is missing source hierarchies; Procurement name is misspelled in target |
| Hierarchy roles (global) | Procurement → Procurement; Sales → Sales; Commerce product → MPTEST; Commodity code → Intrastat | Procurement → Procurment; Sales → Sales | Missing Commerce/Commodity hierarchy assignments and hierarchy-name inconsistency |
| Product categories (global) | 276 | 263 | Different global category sets; compare category trees before transfer |
| Product-category assignments (global) | 201 | 0 | Source assignment set is not present in target |
| Item groups | 7 groups; IDs `100`–`700` | Same 7 IDs | IDs match; source names are English and target names are Swedish |
| Units of measure (global) | 35 | 19 | Target is missing 16 units net; overlapping codes include `kg` vs `Kg` and `m` vs `M`, and some descriptions/precision/base-unit flags differ |
| Tracking dimension groups (global) | 7: Batch, BatchSer, None, Owner, Serial, SerialCont, TDS_FOOD | 6: Batch, BatchSer, None, Owner, Serial, SerialCont | Existing sampled batch/serial behavior matches; source-only `TDS_FOOD` enables batch tracking without physical batch inventory. Review before copying |
| Product lifecycle states (global) | 5: Active, Coffee, EOL, New, Stopped | 0 | Product release lifecycle states are missing in target |
| Product color/size/style groups | 0 in each queried group entity | 0 | Match (empty) |

## Disposition / prerequisites

- Do not bulk-copy the 152 released products without checking dependencies and intended MTO1 scope. Product records can reference dimension groups, item groups, units, lifecycle state, posting profiles, storage/track dimensions, product attributes, and other setup.
- The Procurement hierarchy spelling discrepancy (`Procurment`) and existing Sales hierarchy should be reviewed before changing global category setup.
- Product unit, tracking-group, and lifecycle prerequisites are not fully aligned. Product release should wait until the required unit catalog and lifecycle states are confirmed and the source-specific tracking group is reviewed.
- Product-level transfer should be sequenced after prerequisite global product configuration and before product-dependent warehouse/production setup. No product setup was changed during this comparison.
