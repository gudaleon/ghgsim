# US state EPA consistency check (AN_v1)

Consistency check, not validation. No tolerance and no pass/fail.
Ratio = ghgsim / EPA. AR5, CH4 28, N2O 265, the same GWP pair as
`docs/US_COUNTY_RUN_AN_v2.md`.

Script: `scripts/compare_us_state_epa_AN_v2.py`.
Headline variant: `D_allocated`. Guideline year in the ratio columns below: IPCC 2019.
EPA year: 2022.

## Sources

- ghgsim: `data/us_county_2006_vs_2019_AN_v2.csv.gz`, county `t_co2e_2019` summed to the state and divided by 1,000,000 to MMT CO2e.
- EPA: `AllStateGHGData90-22_v082924.xlsx`, sheet `Data by UNFCCC-IPCC Sectors`, column `Y2022`.
  The units column says Tg. The 50-state sums of the 2022 agriculture leaves are enteric 192.578,
  manure CH4 64.724, manure N2O 16.994, and soil N2O 290.800. Those magnitudes match the
  national MMT CO2e scale used in the county run, so the cells are treated as Tg CO2e.
  Leaf rows only (`sub_category_1` filled).
- The earlier national county comparison used EPA 2025 Table 5-1 soil N2O 291.8.
  This workbook's 50-state soil sum is 290.800. The state ratios use the workbook.

## National rollup from the state sums

`data/us_state_epa_consistency_national_AN_v2.csv`, `D_allocated`, 50 states.
DC has EPA rows and no county Tier 1 result, so DC is excluded from the rollup.

| Category | ghgsim 2019 MMT | EPA 2022 Tg | 2019 / EPA |
|---|---:|---:|---:|
| Enteric CH4 | 183.164 | 192.578 | 0.9511 |
| Manure CH4 | 59.245 | 64.724 | 0.9153 |
| Manure N2O | 16.591 | 16.994 | 0.9763 |
| Soil N2O | 82.385 | 290.800 | 0.2833 |
| Total in scope | 341.385 | 565.096 | 0.6041 |

## State ratios, D_allocated, IPCC 2019 / EPA 2022

A dash means the ratio was not computed. DC has no county result.

| State | Enteric CH4 | Manure CH4 | Manure N2O | Soil N2O | Total in scope |
|---|---:|---:|---:|---:|---:|
| AK | 0.1839 | 0.9904 | 2.3096 | 1.4473 | 0.4493 |
| AL | 0.9712 | 0.5920 | 2.8737 | 0.7837 | 0.9468 |
| AR | 0.9399 | 1.1817 | 2.8289 | 0.4738 | 0.7038 |
| AZ | 0.9696 | 1.0027 | 0.3867 | 0.0545 | 0.4527 |
| CA | 1.0162 | 0.7776 | 0.5361 | 0.1915 | 0.7090 |
| CO | 0.8688 | 0.7948 | 0.3931 | 0.0969 | 0.4755 |
| CT | 0.9914 | 0.6338 | 0.7142 | 0.6686 | 0.7891 |
| DC | — | — | — | — | — |
| DE | 1.0593 | 1.2354 | 2.1064 | 0.9704 | 1.1445 |
| FL | 0.8861 | 0.7650 | 3.9337 | 0.2824 | 0.6006 |
| GA | 0.9270 | 0.6010 | 2.1504 | 0.6040 | 0.8044 |
| HI | 0.8472 | 1.1757 | 5.9166 | 1.5268 | 1.0303 |
| IA | 0.9889 | 1.3228 | 0.6692 | 0.2958 | 0.6595 |
| ID | 0.9437 | 0.5916 | 0.5049 | 0.1981 | 0.6133 |
| IL | 0.9773 | 1.2436 | 0.9445 | 0.3846 | 0.5425 |
| IN | 1.0352 | 1.2976 | 1.2005 | 0.7640 | 0.8970 |
| KS | 0.9789 | 0.5292 | 0.5676 | 0.1656 | 0.4979 |
| KY | 0.9661 | 1.1817 | 4.0115 | 0.6098 | 0.8230 |
| LA | 0.8724 | 0.8142 | 3.6661 | 0.5839 | 0.6894 |
| MA | 0.9879 | 1.9259 | 1.1045 | 1.0408 | 1.0673 |
| MD | 0.9152 | 0.9708 | 1.5174 | 0.7305 | 0.8538 |
| ME | 1.0021 | 0.6230 | 0.9050 | 0.4933 | 0.7174 |
| MI | 0.9947 | 0.6537 | 0.6936 | 0.4291 | 0.6549 |
| MN | 1.0812 | 1.2835 | 0.7073 | 0.2055 | 0.5462 |
| MO | 1.0666 | 1.3052 | 2.4087 | 0.2882 | 0.6638 |
| MS | 0.8984 | 0.7116 | 2.9968 | 0.4614 | 0.6583 |
| MT | 0.7492 | 1.1483 | 5.1554 | 0.0633 | 0.2815 |
| NC | 0.9492 | 0.8564 | 1.8976 | 0.8191 | 0.9093 |
| ND | 0.8749 | 0.9207 | 5.4259 | 0.1701 | 0.3227 |
| NE | 0.9118 | 0.9293 | 0.5070 | 0.1901 | 0.5179 |
| NH | 1.0074 | 0.6853 | 1.0185 | 0.4214 | 0.7362 |
| NJ | 1.0423 | 0.6310 | 0.8674 | 0.5597 | 0.6646 |
| NM | 0.9211 | 0.9122 | 0.6480 | 0.0379 | 0.4309 |
| NV | 0.8336 | 0.5149 | 2.4464 | 0.0540 | 0.4565 |
| NY | 0.9353 | 0.4952 | 1.0004 | 0.5166 | 0.7049 |
| OH | 1.0336 | 1.0650 | 1.1711 | 0.6555 | 0.8249 |
| OK | 0.9377 | 0.8933 | 1.9629 | 0.1400 | 0.6061 |
| OR | 0.8648 | 1.2020 | 1.0720 | 0.2791 | 0.5845 |
| PA | 1.0178 | 1.1021 | 1.4295 | 0.7046 | 0.9482 |
| RI | 1.1062 | 1.8306 | 1.3674 | 1.0146 | 1.0881 |
| SC | 0.9720 | 0.8838 | 2.6390 | 0.5096 | 0.7552 |
| SD | 0.8881 | 0.7356 | 1.2570 | 0.1411 | 0.4267 |
| TN | 0.9376 | 1.0115 | 4.3765 | 0.6884 | 0.8505 |
| TX | 0.9581 | 0.9863 | 0.7626 | 0.1390 | 0.5885 |
| UT | 0.8285 | 0.8357 | 0.7555 | 0.0821 | 0.5075 |
| VA | 0.9710 | 1.0808 | 2.9923 | 0.6521 | 0.8977 |
| VT | 0.8817 | 0.5680 | 0.9287 | 0.4853 | 0.7073 |
| WA | 0.9311 | 0.5503 | 0.5993 | 0.2129 | 0.5194 |
| WI | 1.0385 | 0.7200 | 0.6381 | 0.3488 | 0.7070 |
| WV | 0.9755 | 1.2092 | 3.1212 | 0.2993 | 0.7362 |
| WY | 0.8235 | 0.9159 | 2.4866 | 0.0979 | 0.3737 |

## Soil N2O: where the 0.2833 ratio sits

ghgsim county results label direct, volatilization, and leaching. They do not label cropland or grassland.
EPA labels Cropland and Grassland, each split Direct and Indirect.
No ghgsim cropland/grassland ratio is computed.

National, 50 states, `D_allocated`, IPCC 2019:

| Piece | ghgsim MMT | EPA Tg | ratio |
|---|---:|---:|---:|
| Direct | 64.993 | 262.476 | 0.2476 |
| Indirect | 17.392 | 28.324 | 0.6140 |
| Soil total | 82.385 | 290.800 | 0.2833 |

EPA direct is the larger official piece: cropland direct 180.348 and grassland direct 82.128.
EPA indirect is cropland indirect 22.245 and grassland indirect 6.079.
ghgsim indirect is volatilization 9.027 plus leaching 8.365.

ghgsim soil by source, same run, MMT CO2e: synthetic N 48.467, crop residue 14.751,
manure N applied 10.369, PRP cattle/swine/poultry 8.441, PRP sheep and other 0.358.

The county run omits a zero row. `AN_v2` treats a missing leaching or volatilization row,
in a state that has direct soil rows, as zero. `AN_v1` left those indirect cells blank.
Use the `AN_v2` soil file.

State soil ratios and the EPA cropland/grassland direct amounts:

| State | ghgsim direct / EPA direct | ghgsim indirect / EPA indirect | ghgsim soil / EPA soil | EPA cropland direct | EPA grassland direct |
|---|---:|---:|---:|---:|---:|
| AL | 0.6002 | 1.7341 | 0.7837 | 0.964630 | 0.781613 |
| AK | 1.4575 | 1.4069 | 1.4473 | 0.000291 | 0.008503 |
| AZ | 0.0479 | 0.1474 | 0.0545 | 0.592502 | 3.042702 |
| AR | 0.4074 | 0.8525 | 0.4738 | 3.728680 | 1.031773 |
| CA | 0.1867 | 0.2188 | 0.1915 | 4.509694 | 2.334298 |
| CO | 0.0867 | 0.2712 | 0.0969 | 3.226248 | 3.449812 |
| CT | 0.5883 | 1.0156 | 0.6686 | 0.063069 | 0.019829 |
| DE | 0.8361 | 1.5697 | 0.9704 | 0.206469 | 0.013617 |
| DC | — | — | — | 0.000100 | 0.000742 |
| FL | 0.2090 | 0.9625 | 0.2824 | 1.858954 | 1.794454 |
| GA | 0.5068 | 1.0222 | 0.6040 | 1.320745 | 0.593581 |
| HI | 1.3609 | 2.2200 | 1.5268 | 0.008672 | 0.055847 |
| ID | 0.1870 | 0.3111 | 0.1981 | 2.949671 | 1.324367 |
| IL | 0.3649 | 0.5367 | 0.3846 | 13.419552 | 0.697015 |
| IN | 0.6626 | 1.4408 | 0.7640 | 7.104079 | 0.466626 |
| IA | 0.2900 | 0.3438 | 0.2958 | 17.152101 | 1.355632 |
| KS | 0.1580 | 0.2597 | 0.1656 | 12.204343 | 4.019210 |
| KY | 0.4943 | 1.4185 | 0.6098 | 2.553238 | 1.352273 |
| LA | 0.5054 | 1.0905 | 0.5839 | 2.669905 | 0.768741 |
| ME | 0.4253 | 0.8343 | 0.4933 | 0.140896 | 0.044091 |
| MD | 0.6524 | 1.2125 | 0.7305 | 0.534103 | 0.116368 |
| MA | 0.9540 | 1.4693 | 1.0408 | 0.081427 | 0.032550 |
| MI | 0.3883 | 0.6765 | 0.4291 | 3.272664 | 0.692821 |
| MN | 0.2098 | 0.1669 | 0.2055 | 11.962774 | 1.740800 |
| MS | 0.3637 | 1.1238 | 0.4614 | 2.611348 | 0.648383 |
| MO | 0.2610 | 0.4838 | 0.2882 | 7.561177 | 2.427783 |
| MT | 0.0568 | 0.2916 | 0.0633 | 5.865063 | 6.505007 |
| NE | 0.1869 | 0.2227 | 0.1901 | 12.124268 | 4.185773 |
| NV | 0.0440 | 0.2519 | 0.0540 | 0.204510 | 0.856170 |
| NH | 0.3357 | 0.9066 | 0.4214 | 0.036262 | 0.023111 |
| NJ | 0.5412 | 0.6419 | 0.5597 | 0.168039 | 0.039341 |
| NM | 0.0314 | 0.1590 | 0.0379 | 0.629128 | 4.545828 |
| NY | 0.4043 | 1.3216 | 0.5166 | 1.851615 | 0.651583 |
| NC | 0.6874 | 1.3891 | 0.8191 | 2.026999 | 0.454532 |
| ND | 0.1646 | 0.2656 | 0.1701 | 11.489964 | 2.247884 |
| OH | 0.5669 | 1.2066 | 0.6555 | 5.276489 | 0.562619 |
| OK | 0.1259 | 0.2667 | 0.1400 | 3.327474 | 3.981743 |
| OR | 0.2451 | 0.5644 | 0.2791 | 1.661045 | 1.415273 |
| PA | 0.5547 | 1.7024 | 0.7046 | 1.823587 | 0.523216 |
| RI | 0.9546 | 1.2843 | 1.0146 | 0.010180 | 0.006605 |
| SC | 0.4592 | 0.7490 | 0.5096 | 0.694479 | 0.236525 |
| SD | 0.1353 | 0.2254 | 0.1411 | 9.667727 | 4.518129 |
| TN | 0.5717 | 1.4308 | 0.6884 | 1.939263 | 1.046204 |
| TX | 0.1190 | 0.3807 | 0.1390 | 9.315562 | 13.347979 |
| UT | 0.0718 | 0.2100 | 0.0821 | 0.630542 | 1.171481 |
| VT | 0.3802 | 1.0990 | 0.4853 | 0.240193 | 0.088421 |
| VA | 0.5145 | 1.4575 | 0.6521 | 0.938100 | 0.750674 |
| WA | 0.1903 | 0.5099 | 0.2129 | 2.707865 | 0.946913 |
| WV | 0.1924 | 0.9893 | 0.2993 | 0.174285 | 0.309093 |
| WI | 0.3003 | 0.7253 | 0.3488 | 5.608015 | 1.201451 |
| WY | 0.0899 | 0.2165 | 0.0979 | 1.240268 | 3.699869 |

## Scope notes

- Rice cultivation, field burning, liming, and urea CO2 are in the EPA workbook and outside this county run.
- Manure N2O on the ghgsim side is direct plus indirect volatilization plus indirect leaching, matching the national county comparison.
- State manure N2O ratios are not close to 1 in every state even though the 50-state ratio is 0.9763. The table reports the computed ratios only.
