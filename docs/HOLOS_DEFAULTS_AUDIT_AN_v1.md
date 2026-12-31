# Holos defaults audit (AN_v1)

Standing rule, 2026-12-31: IPCC 2006, the 2019 Refinement, and the peer-reviewed literature are the authority. Where Holos print or C# differs, the ghgsim default follows IPCC or the literature, and the Holos behaviour stays only as a named fork. Where the literature is unclear, the item is an open question.

This audit does not overwrite earlier param, fork, or trace files. New defaults are in `data/holos_params_us_AN_v4.csv` and `data/holos_params_canada_AN_v11.csv`. Named forks for the flipped values are in `data/holos_named_forks_defaults_AN_v1.json`. The loaded fork registry stays `data/holos_forks_AN_v10.json`, because the existing fork-set test pins that id set and this task adds files only.

IPCC 2006 and IPCC 2019 disagree on dairy Nrate and on pasture MCF. Those edition differences are open questions. The flipped defaults use the IPCC 2006 cells named for this audit: North America dairy Nrate 0.44, other-cattle B0 0.19, and the pasture MCF for the actual climate.

## Flipped defaults

| Item | Holos or previous ghgsim value | IPCC or literature value | Current ghgsim default | Action |
|---|---|---|---|---|
| US dairy Nrate, VT and DE | 0.47 | IPCC 2006 Table 10.19 p. 10.59: North America dairy 0.44; Asia dairy 0.47. IPCC 2019 Table 10.19 (Updated) p. 10.83: North America dairy 0.59 | 0.44 | Default flipped. 0.47 kept as named fork `HOLOS.Nrate.dairy.us_asia_0.47`. 2019 value 0.59 left as an open question. No EPA dairy Nrate cell was used. |
| US beef B0, VT and DE | 0.17 | IPCC 2006 Table 10A-5 p. 10.78: North America other cattle Bo 0.19. IPCC 2019 Table 10.16A (Updated) p. 10.67: non-dairy cattle North America 0.19. EPA 2025 Annex 3 Part B Table A-154: dairy heifers and NOF cattle 0.17; feedlot 0.33 | 0.19 | Default flipped. 0.17 kept as named fork and as the EPA NOF option. Feedlot 0.33 kept as a selectable EPA option. |
| US pasture MCF | 0.02 | IPCC 2006 Table 10.17 p. 10.44: pasture 1.0% at MAT <=10 C and, in the verified temperature rows, at 11-14 C; 1.5% at 15 C; 2.0% at MAT >=26 C. VT county MAT is 4.88-7.45 C. DE county MAT is 12.87-13.75 C. IPCC 2019 Table 10.17 (Updated) p. 10.69: pasture MCF 0.0047 for all climates | 0.01 | Default flipped to the climate of the VT and DE counties that consume this key. 0.015 is stored as the 15 C cell. 0.02 kept as named fork `HOLOS.MCF.pasture.us_warm_0.02`. 2019 value 0.0047 left as an open question. The existing VT/DE runner applies this one US key to the cool, temperate, and 15 C slots. |
| Canada beef B0 | 0.17 | Same IPCC cells as the US beef B0 row: 0.19 | 0.19 | Default flipped in `holos_params_canada_AN_v11.csv`. 0.17 kept as named fork `HOLOS.B0.beef.canada_holos_0.17`. |
| Canada pasture MCF, cool key | 0.015 | IPCC 2006 Table 10.17 p. 10.44: cool pasture MCF 0.01. The value 0.015 is the 15 C cell | 0.01 | Default flipped. 0.015 kept as named fork `HOLOS.MCF.pasture.canada_cool_holos_0.015`. |

Canada dairy Nrate was already 0.44, IPCC 2006 Table 10.19 p. 10.59. No change.

## Forks already defaulting away from the Holos-coded path

| Item | Holos value | IPCC or literature value | Current ghgsim default | Action |
|---|---|---|---|---|
| `HOLOS.GE.digestibility` | TDN% in the Eq 10.3 denominator | IPCC 2006 Eq 10.3 p. 10.16: DE%/100 | `source_correct` | No flip. Holos path remains the named fork. |
| `HOLOS.ENTERIC.calf_zero` | Dairy calf enteric CH4 = 0 | IPCC 2006 Eq 10.21 p. 10.30 | `source_correct` | No flip. |
| `HOLOS.VS.digestibility` | TDN% in the Eq 10.24 term | IPCC 2006 Eq 10.24 p. 10.54: 1 - DE%/100 | `source_correct` | No flip. |
| `HOLOS.VS.urinary_energy` | UE 0.02 when grain >= 85% | IPCC 2006 p. 10.54: UE 0.04 typical; 0.02 when DE% > about 80% | `source_correct` | No flip. |
| `HOLOS.VS.calf_coeff` | VS = 0.0093 * live weight | IPCC 2006 Eq 10.24 p. 10.54 | `source_correct` | No flip. The 0.0093 coefficient stays Holos-only and is not the default. |
| `HOLOS.CH4.cover_reduction` | MCF-free covered tank path, crust reduction 0.40, solid cover 0.25 | IPCC 2006 Table 10.17 p. 10.44 with-crust MCF already includes the crust reduction | `source_correct` | No flip. Solid-cover 0.25 remains unverified and fork-only. |
| `HOLOS.NEX.calf_nrate` | 0.078 kg N/head/day | IPCC 2006 Eq 10.30 with Table 10.19 Nrate | `source_correct` | No flip. 0.078 stays fork-only. |
| `HOLOS.CH4.turkey_zero` | Turkey manure CH4 = 0 | IPCC 2006 Eq 10.23 | `source_correct` | No flip. |
| `HOLOS.N2O.ef1` | Liang 2020 / Holos V4 Sec 2.5 EF | IPCC 2006 Table 11.1 EF1 = 0.01 | `ipcc2006_ef1` | No flip. The Liang path remains a model-version option and still needs FR_Topo for dry counties. |
| `HOLOS.CH4.liquid_tank` | Holos V4 liquid tank | IPCC 2006 Eq 10.23 | `ipcc2006_eq10_23` | No flip. |
| `HOLOS.STORAGE.year_reset` | Discard carryover on 1 January | Eq 4.1.3-5 has no year boundary | `source_correct` | No flip. Active only if the Holos tank model is selected. |
| `HOLOS.STORAGE.temp_window` | 31-day inclusive window | Holos 2026 print: last 30 days | `source_correct` | No flip. The print is the cited method for this fork. |
| `HOLOS.STORAGE.cli_no_drain` | CLI removal fraction forced to 0 | Eq 4.1.3-6 | `source_correct` | No flip. |
| `HOLOS.STORAGE.carbon_removal` | Carbon stock not reduced on removal | Eq 4.1.3-15 and Eq 4.1.3-17 | `source_correct` | No flip. |
| `HOLOS.NEX.swine_prgain_weight` | Median of start and end weight | Holos 2026 print: final body weight of the stage | `source_correct` | No flip. |
| `HOLOS.NEX.preweaned_bedding` | Bedding amount set to 0 | Holos 2026 print p. 172: a user non-zero rate is counted | `source_correct` | No flip. |
| `HOLOS.NEX.dairy_calf_bedding` | Per-head rate stored as the group amount | Eq 4.2.1-32 | `source_correct` | No flip. |
| `HOLOS.N2OIND.tan_removal` | Daily TAN stock not reduced | Eq 4.3.2-11 and Eq 4.3.3-14 | `source_correct` | No flip. |

## Holos-only or Holos-cited defaults that were not flipped

| Item | Holos value | IPCC or literature value | Current ghgsim default | Action |
|---|---|---|---|---|
| Lactating dairy Ym, Canada | 5.6% GE | IPCC 2006 Table 10.12 p. 10.30: dairy Ym 6.5. IPCC 2019 Table 10.12 (Updated) p. 10.46: dairy Ym 5.7, 6.0, 6.3, or 6.5 by diet and NDF. ECCC text gives a 5.5-5.7% range, not a 5.6 point | 5.6, fork default `eccc_2022_canada` | Open question. Not flipped. |
| Dairy dry close-up Ym | 6.3 | IPCC 2019 Table 10.12 p. 10.46 dairy medium Ym 6.3; footnote 4 dry phase 6.3 | 6.3 | No flip. The coefficient trace already matches this cell. |
| Dairy dry far-off Ym | 7.0 | IPCC 2019 non-dairy forage >75% Ym 7.0; footnote 4 low-production dry cows 7.0 | 7.0 | No flip. High-production dry cows would be 6.3 under that footnote. Diet class is not decided here. |
| Dairy heifer high-fiber Ym | 7.0 | IPCC 2019 non-dairy forage >75% Ym 7.0 | 7.0 | No flip. |
| Dairy heifer low-fiber Ym | 6.3 | IPCC 2019 non-dairy mixed Ym 6.3 | 6.3 | No flip. |
| Beef cow-calf Ym, three diet rows | 7.0 | IPCC 2019 non-dairy forage >75% Ym 7.0 | 7.0 | No flip. |
| Beef backgrounder Ym | 6.3 | IPCC 2019 non-dairy mixed Ym 6.3 | 6.3 | No flip. |
| Beef finisher corn Ym | 3.0 | IPCC 2019 feedlot steam-flaked corn Ym 3.0 | 3.0 | No flip. |
| Beef finisher barley Ym | 3.5 | IPCC 2019 feedlot other grains Ym 4.0; IPCC 2006 feedlot Ym 3.0. No 3.5 cell | 3.5 | Open question. Not flipped. |
| Canada TAM rows for dairy and beef | Holos Table 16 values, including dairy lactating 687 kg | IPCC 2006 Table 10A-4 North America dairy mass 604 kg is the regional default already cited in the coefficient trace. The claimed Lactanet 2020 table cell for 687 kg was not found | Holos values | Open question. Country herd weights and IPCC regional masses are both published kinds of default, and the measured weights in the trace do not agree on one replacement. |
| Swine, poultry, lime, and urea aliases | IPCC 2006 regional values already stored | Same IPCC 2006 cells | Those IPCC values | No flip. They are IPCC aliases, not Holos-invented coefficients. |
| Holos grain UE threshold 85% | 85 | IPCC switch is DE% about 80, used by the default fork | Fork-only | No flip. |
| Tank constants T1, E, R, MDP, 0.95 cap | Holos 2026 print values | Mangino 2001 was not reopened for this audit | Used only if the Holos tank option is selected | No flip. The default manure CH4 path remains IPCC Eq 10.23. |
| US EPA GE, TAM, VS, Nex, and state Ym for VT and DE | EPA 2025 Table A-177 values | These are US inventory values, already verified against that table | EPA values | No flip. They are selectable cited US values, not silent Holos defaults. |

## Open questions for Alex

1. Lactating dairy Ym default: Holos 5.6, IPCC 2006 6.5, IPCC 2019 diet classes 5.7-6.5, or the ECCC 5.5-5.7 range.
2. US dairy Nrate: IPCC 2006 North America 0.44, now the default, or IPCC 2019 North America 0.59.
3. Pasture MCF: IPCC 2006 climate bands, now the default, or IPCC 2019 0.0047.
4. Barley finisher Ym 3.5: IPCC 2006 feedlot 3.0 or IPCC 2019 other-grain feedlot 4.0.
5. Canada TAM: keep the Holos herd weights, or replace them with IPCC regional masses.
6. US FR_Topo: see `docs/FR_TOPO_US_AN_v1.md`. No county FR_Topo was assigned.
