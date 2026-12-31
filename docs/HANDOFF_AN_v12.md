# Goal 4: Holos Route A - Implementation Status

**Version:** AN_v12  
**Date:** 2026-12-31  
**Branch:** cursor/phase-e-manure-nitrogen-ba38  
**Base:** cursor/phase-d-storage-carbon-ba38  
**Status:** Accounting plan v2 adds the validation stage and the equation lineage

Does not overwrite `docs/HANDOFF_AN_v11.md`.

## Plan addition

`docs/ACCOUNTING_PLAN_US_CA_AN_v2.md` carries the v1 plan forward and adds
two sections. `docs/ACCOUNTING_PLAN_US_CA_AN_v1.md` is unchanged.

Validation is a required stage. The Ontario budget check against a
government estimate was not found in this checkout. The method reused is
the US county EPA ratio in `docs/US_COUNTY_RUN_AN_v2.md`. That method
states no tolerance. Canada targets are the opened 2026 NIR folder F
agriculture workbooks. US targets are EPA's state workbook
`AllStateGHGData90-22_v082924.xlsx`. No provincial or state ratio was
computed.

The lineage section names the equation source of each module. Default
equations are IPCC. Holos V4 supplies the liquid tank, storage carbon,
Section 4.2 nitrogen, and the optional Liang soil factor.

## Still open

- Section 4.2 manure nitrogen is unchanged from handoff v11.
- County `holos_liang2020` still needs `FR_Topo` for dry counties.
- Daily temperature for the Vermont/Delaware liquid-tank comparison is not
  in this repo.
- ECCC 2022 NIR PDF for dairy Ym 5.6% was not opened. The 5.6% point stays
  UNVERIFIED.
- Eq 4.1.3-18 is still not added.
- Section 4.3 indirect N2O is not stepped.
- The Ontario overwintering-maize rerun in FINDINGS_AN_v12 is still an
  author decision.
- National runs were not started.
- A pass/fail tolerance for the inventory comparison is an author decision.
