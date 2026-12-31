# Goal 4: Holos Route A - Implementation Status

**Version:** AN_v11  
**Date:** 2026-12-31  
**Branch:** cursor/phase-e-manure-nitrogen-ba38  
**Base:** cursor/phase-d-storage-carbon-ba38  
**Status:** Phase E manure nitrogen (Section 4.2, three code-vs-print forks)

Does not overwrite `docs/HANDOFF_AN_v10.md`.

## Phase E

Section 4.2 is implemented in `src/ghgsim/modules/holos/manure_nitrogen.py`.
The IPCC 2006 manure-N2O module is unchanged.

Equations that match the print and the opened C# at `16c0fa7` are listed in
`docs/PHASE_E_MANURE_NITROGEN_AN_v1.md`. Three places the C# departs from
the print are forks, defaulting to the print:

- `HOLOS.NEX.swine_prgain_weight`: Table 40 lookup at the final weight, not
  the median of start and end weight.
- `HOLOS.NEX.preweaned_bedding`: a user non-zero bedding rate on beef
  calves, lambs, and unweaned piglets is counted. The C# sets those amounts
  to 0.
- `HOLOS.NEX.dairy_calf_bedding`: dairy-calf bedding amount is the rate
  times the number of animals. The C# stores the per-head rate.

Registry `data/holos_forks_AN_v9.json`. Trace `data/coefficient_trace_AN_v11.csv`.
Diagram `docs/figures/fork_diagram_AN_v8`.

Diet, bedding, emission-factor, and Table 42 values that were not opened
stay inputs. No national nitrogen total.

## Still open

- County `holos_liang2020` still needs `FR_Topo` for dry counties. May–October
  P and PE are in `data/county_p_pe_may_oct_AN_v2.csv`. Most US counties are
  dry under Hargreaves. No national Liang total.
- Daily temperature for the Vermont/Delaware liquid-tank comparison is not
  in this repo.
- ECCC 2022 NIR PDF for dairy Ym 5.6% was not opened. ECCC 2024 and 2025
  give a 5.5–5.7% range only. The 5.6% point stays UNVERIFIED.
- Eq 4.1.3-18 is still not added.
- Section 4.3 indirect N2O is not stepped.
- The Ontario overwintering-maize rerun in FINDINGS_AN_v12 is still an
  author decision.
- The accounting plan is `docs/ACCOUNTING_PLAN_US_CA_AN_v1.md`. National
  runs were not started.
