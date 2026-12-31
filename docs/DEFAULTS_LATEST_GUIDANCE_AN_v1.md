# Defaults follow the latest guidance (AN_v1)

Standing rule, 2026-12-31: the latest authoritative guidance overrides earlier guidance. The IPCC 2019 Refinement overrides IPCC 2006, and newer peer-reviewed literature overrides older literature. The latest source is the default. IPCC 2006, Holos print or C#, EPA, and older literature stay as named cited forks. Holos is never the authority.

This note does not overwrite `docs/HOLOS_DEFAULTS_AUDIT_AN_v1.md` or the earlier param files. New defaults are in `data/holos_params_us_AN_v5.csv` and `data/holos_params_canada_AN_v12.csv`. Named forks are in `data/holos_named_forks_defaults_AN_v2.json`. The loaded fork registry stays `data/holos_forks_AN_v10.json`, because the existing fork-set test pins that id set.

IPCC 2019 cells below were already verified in `data/ipcc_params_AN_v10.csv` and were re-read in the opened 2019 Refinement Volume 4 Chapter 10 text for this note.

## Defaults changed

| Item | Old default | New default | Source | Fork name |
|---|---|---|---|---|
| US dairy Nrate, VT and DE | 0.44 | 0.59 | IPCC 2019 Table 10.19 (Updated) p. 10.83, North America dairy | `HOLOS.Nrate.dairy\|VT.ipcc2006_0.44` and `HOLOS.Nrate.dairy\|DE.ipcc2006_0.44`. The Asia 0.47 forks stay. |
| Canada dairy Nrate | 0.44 | 0.59 | IPCC 2019 Table 10.19 (Updated) p. 10.83 | `HOLOS.Nrate.dairy\|canada.ipcc2006_0.44` |
| US other-cattle Nrate, VT and DE | 0.31 | 0.40 | IPCC 2019 Table 10.19 (Updated) p. 10.83, North America other cattle | `HOLOS.Nrate.beef\|VT.ipcc2006_0.31` and `HOLOS.Nrate.beef\|DE.ipcc2006_0.31` |
| Canada other-cattle Nrate | 0.31 | 0.40 | IPCC 2019 Table 10.19 (Updated) p. 10.83 | `HOLOS.Nrate.beef\|canada.ipcc2006_0.31` |
| US pasture MCF | 0.01 | 0.0047 | IPCC 2019 Table 10.17 (Updated) continued p. 10.69. Use with B0 0.19 | `HOLOS.MCF.pasture\|US.ipcc2006_0.01`. The 15 C cell 0.015 and warm cell 0.02 stay. |
| Canada pasture MCF, cool key | 0.01 | 0.0047 | IPCC 2019 Table 10.17 (Updated) continued p. 10.69 | `HOLOS.MCF.pasture\|cool.ipcc2006_0.01`. The Holos 0.015 fork stays. |
| Canada barley finisher Ym | 3.5 | 4.0 | IPCC 2019 Table 10.12 (Updated) p. 10.46, feedlot other grains, 0-15% forage | `HOLOS.Ym.beef_finisher_barley\|canada.holos_3.5`. IPCC 2006 feedlot 3.0 is `HOLOS.Ym.beef_finisher_barley\|canada.ipcc2006_3.0`. |
| Canada dairy TAM, lactating and dry | 687 | 650 | IPCC 2019 Table 10A.5 (New) p. 10.117, North America dairy cattle | `HOLOS.TAM.dairy_lactating\|canada.holos_687` and `HOLOS.TAM.dairy_dry\|canada.holos_687`. IPCC 2006 dairy mass 604 is also kept as a fork. |
| Canada beef-cow TAM, lactating and dry | 610 | 407 | IPCC 2019 Table 10A.5 (New) p. 10.117, North America other cattle. The table has no separate beef-cow cell | `HOLOS.TAM.beef_cow_lactating\|canada.holos_610` and `HOLOS.TAM.beef_cow_dry\|canada.holos_610` |
| US dairy TAM, VT and DE | 679.9 | 650 | IPCC 2019 Table 10A.5 (New) p. 10.117 | `HOLOS.TAM.dairy\|VT.epa_679.9` and `HOLOS.TAM.dairy\|DE.epa_679.9` |
| US beef TAM, VT and DE | 488.7 | 407 | IPCC 2019 Table 10A.5 (New) p. 10.117, North America other cattle | `HOLOS.TAM.beef\|VT.epa_488.7` and `HOLOS.TAM.beef\|DE.epa_488.7` |
| Canada market swine Nrate | 0.42 | 0.46 | IPCC 2019 Table 10.19 (Updated) p. 10.83, finishing | `HOLOS.Nrate.market_swine\|ipcc2006_na.ipcc2006_0.42` |
| Canada market swine TAM | 46 | 61 | IPCC 2019 Table 10A.5 (New) p. 10.117, finishing | `HOLOS.TAM.market_swine\|ipcc2006_na.ipcc2006_46` |
| Canada breeding swine TAM | 198 | 184 | IPCC 2019 Table 10A.5 (New) p. 10.117, breeding | `HOLOS.TAM.breeding_swine\|ipcc2006_na.ipcc2006_198` |
| Canada layers Nrate | 0.83 | 1.13 | IPCC 2019 Table 10.19 (Updated) p. 10.83, hens >= 1 yr | `HOLOS.Nrate.layers\|ipcc2006_na.ipcc2006_0.83` |
| Canada layers TAM | 1.8 | 1.5 | IPCC 2019 Table 10A.5 (New) p. 10.117, hens >= 1 yr | `HOLOS.TAM.layers\|ipcc2006_na.ipcc2006_1.8` |
| Canada broilers Nrate | 1.10 | 1.59 | IPCC 2019 Table 10.19 (Updated) p. 10.83 | `HOLOS.Nrate.broilers\|ipcc2006_na.ipcc2006_1.10` |
| Canada broilers TAM | 0.9 | 1.4 | IPCC 2019 Table 10A.5 (New) p. 10.117 | `HOLOS.TAM.broilers\|ipcc2006_na.ipcc2006_0.9` |

## Values that already match the 2019 cell

These defaults did not change value. The new param files cite the 2019 table.

| Item | Value | 2019 source |
|---|---|---|
| Dairy B0, US and Canada | 0.24 | Table 10.16A (Updated) p. 10.67 |
| Other-cattle B0, US and Canada | 0.19 | Table 10.16A (Updated) p. 10.67 |
| US solid-storage MCF, 15 C key | 0.04 | Table 10.17 (Updated) p. 10.68, temperate |
| US daily-spread MCF, 15 C key | 0.005 | Table 10.17 (Updated) p. 10.68, temperate |
| Canada cool solid-storage MCF | 0.02 | Table 10.17 (Updated) p. 10.68 |
| Canada temperate solid-storage MCF | 0.04 | Table 10.17 (Updated) p. 10.68 |
| Canada cool daily-spread MCF | 0.001 | Table 10.17 (Updated) p. 10.68 |
| Canada breeding-swine Nrate | 0.24 | Table 10.19 (Updated) p. 10.83 |
| Canada turkey Nrate | 0.74 | Table 10.19 (Updated) p. 10.83 |
| Canada turkey TAM | 6.8 | Table 10A.5 (New) p. 10.117 |

## Not flipped

| Item | Current default | Why it stays |
|---|---|---|
| Canada lactating dairy Ym | 5.6 | IPCC 2019 Table 10.12 (Updated) p. 10.46 has four dairy cells: 5.7, 6.0, 6.3, and 6.5. Annex 10A.1 p. 10.103 lists North America dairy milk yield 28.0 kg/day and feed digestibility 71%, which is the high-producing DE >= 70 band, but that annex has no NDF cell. The 5.7 and 6.0 cells are split by NDF. Annex 10A.1 also lists a regional CH4 conversion of 5.86%, which is not a Table 10.12 cell. No single 2019 Ym was assigned. |
| US dairy Ym, VT 5.7 and DE 5.8 | EPA 2025 Table A-177 | Same Table 10.12 split. The EPA values stay as the stored US inventory values until a diet class is assigned. |
| US GE, VS, and Nex | EPA 2025 Table A-177 | IPCC 2019 publishes VS and N excretion as rates per 1000 kg, not as the EPA kg/day and kg/year cells. Those EPA cells are a different quantity. |
| Canada dairy heifer, bull, and calf TAM, and beef bull TAM | Holos values | Table 10A.5 has dairy cattle and other cattle masses, not those subclass cells. |
| Liquid, lagoon, and pit MCF | IPCC 2006 temperature cells | IPCC 2019 Table 10.17 gives climate-zone and retention-time cells. The stored keys do not name a retention time, so no single 2019 cell was substituted. |
| Canada swine and poultry VS | IPCC 2006 kg VS/head/day | IPCC 2019 publishes VS rates per 1000 kg. That is a different quantity from the stored kg/head/day aliases. |

## Tests

Existing tests that pin the IPCC 2006 defaults still read `holos_params_us_AN_v4.csv` and `holos_params_canada_AN_v11.csv`. Those files were not edited. New expectations are in `tests/test_defaults_latest_guidance_AN_v1.py`. No existing test was deleted or rewritten.

## 50-state consistency check

Script: `scripts/compare_us_state_epa_AN_v3.py`. Headline variant `D_allocated`. Ratio = ghgsim IPCC 2019 / EPA 2022.

The county Tier 1 file `data/us_county_2006_vs_2019_AN_v2.csv.gz` already uses IPCC 2019 factors. It does not read the Holos parameter files. The rerun therefore matches the previous check.

| Category | Before ghgsim 2019 MMT | After ghgsim 2019 MMT | Before / EPA | After / EPA |
|---|---:|---:|---:|---:|
| Enteric CH4 | 183.164 | 183.164 | 0.9511 | 0.9511 |
| Manure CH4 | 59.245 | 59.245 | 0.9153 | 0.9153 |
| Manure N2O | 16.591 | 16.591 | 0.9763 | 0.9763 |
| Soil N2O | 82.385 | 82.385 | 0.2833 | 0.2833 |
| Total in scope | 341.385 | 341.385 | 0.6041 | 0.6041 |

Before and after by category are in `data/us_state_epa_consistency_before_after_AN_v3.csv`. State rows are in `data/us_state_epa_consistency_AN_v3.csv`.
