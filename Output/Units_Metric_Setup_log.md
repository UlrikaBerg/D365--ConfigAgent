# Standard metric units setup

- Date: 2026-10-23
- Environment: https://fment-standard-temp.operations.eu.dynamics.com/
- UI company verified: MTO1
- Scope: Shared units and standard conversions; available across legal entities.
- Approval: User selected the broader standard metric set from the Unit creation wizard after shared scope was explained.
- Method: Organization administration > Setup > Units > Units > Unit creation wizard. Form tools used following entity-discovery schema errors encountered in this session and the user's explicit selection of the wizard.
- Options: Metric units and metric conversion factors enabled; U.S. units and U.S. conversion factors disabled. Wizard default descriptions, precisions and rounding retained.

## Execution and evidence

The wizard preview listed 19 units and 48 directional standard conversion records across two pages (25 + 23). Finish was invoked. The Units form was reopened, and all 19 saved symbols were read back with no further page available.

| Class | Saved symbols |
|---|---|
| Quantity | Quantity |
| Length | mm, cm, m, km |
| Area | mm2, cm2, m2 |
| Liquid volume | ml, cl, dl, l |
| Dry volume | mm3, cm3, m3 |
| Mass | t, mg, g, kg |

Standard conversions were reopened for cl and these saved definitions were verified: 1 cl = 1/10 dl; 1 cl = 1/100 l; 1 cl = 10 ml. All use To nearest rounding.

## Validation limits and follow-up

- All 19 unit symbols: persisted and verified.
- Conversion setup: wizard completed; three saved conversion records spot-checked. The remaining 45 previewed conversions were not individually read back.
- Preview descriptions were populated, but the reopened Units form returned an empty description for selected unit cl; translated descriptions were not independently verified.
- No ea, box, pallet or hour units were added: they were not part of the metric wizard preview.
- No product-specific packaging conversions, product assignments, or transactional tests were performed.
- No existing records were intentionally deleted or overwritten. No posting was performed.