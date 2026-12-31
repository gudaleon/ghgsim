# US county path with IPCC 2019 defaults (AN_v1)

The county Tier 1 run in `scripts/run_us_county_2006_vs_2019_AN_v2.py` already reads IPCC 2019 cells from `data/ipcc_params_AN_v10.csv`. It does not read Holos parameter files. The v2 county outputs and `tests/test_us_county_AN_v2.py` are unchanged.

The new path is `scripts/run_us_county_ipcc2019_defaults_AN_v1.py`. It checks that the flipped US defaults in `data/holos_params_us_AN_v5.csv` match the IPCC 2019 cells the county path uses:

| Holos v5 default | IPCC 2019 cell | Value |
|---|---|---:|
| Dairy Nrate, VT and DE | `IPCC2019.Nrate.dairy\|north_america` | 0.59 |
| Other cattle Nrate, VT and DE | `IPCC2019.Nrate.other_cattle\|north_america` | 0.40 |
| Dairy TAM, VT and DE | `IPCC2019.TAM.dairy\|north_america` | 650 |
| Pasture MCF | `IPCC2019.MCF.pasture\|all` | 0.0047 |

The check manifest is `data/us_county_ipcc2019_defaults_manifest_AN_v1.json`.

The 50-state category check was rerun from the same county file by `scripts/compare_us_state_epa_AN_v4.py`. Headline `D_allocated`, IPCC 2019 / EPA 2022:

| Category | ghgsim MMT | EPA Tg | Ratio |
|---|---:|---:|---:|
| Enteric CH4 | 183.163837 | 192.577668 | 0.9511 |
| Manure CH4 | 59.245279 | 64.724489 | 0.9153 |
| Manure N2O | 16.591157 | 16.993676 | 0.9763 |
| Soil N2O | 82.385144 | 290.800366 | 0.2833 |
| Total in scope | 341.385417 | 565.096199 | 0.6041 |
| Direct soil N2O | 64.992826 | 262.476265 | 0.2476 |
| Indirect soil N2O | 17.392318 | 28.324101 | 0.6140 |

These ratios match `data/us_state_epa_consistency_national_AN_v3.csv`. The county path already used the 2019 defaults, so wiring those defaults does not change the category check. US dairy Ym in the Holos file is not an input to this county Tier 1 path, which uses IPCC enteric emission factors.

The soil ratios after FR_Topo are a separate check. They are not the category ratios in this table. After the v1 drainage FR_Topo, national soil N2O / EPA is 0.5461. After the v2 artificial-drainage correction it is 0.4666. Enteric CH4, manure CH4, and manure N2O stay at the ratios above.
