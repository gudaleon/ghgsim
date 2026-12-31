# US county FR_Topo artificial-drainage correction (AN_v3)

This note records the named option `HOLOS.N2O.fr_topo_us_drainage_v2`. It is not a published Liang or Rochette value. The earlier drainage crosswalk stays in `docs/FR_TOPO_US_AN_v2.md` as `HOLOS.N2O.fr_topo_us_drainage_v1`.

## Why the correction exists

The v1 fraction counts CDL cultivated cells on SSURGO map units whose dominant natural drainage class is poorly or very poorly drained. Natural drainage class does not record tile or ditch drainage. Poorly drained cropland that is artificially drained is not treated as wet by this correction.

## Drainage data

Primary source: USDA NASS Census of Agriculture, land drained by tile, acres.

- County table: 2022 Census of Agriculture, Volume 1, Chapter 2, Table 41, Land Use Practices.
- National table: 2022 Census of Agriculture, Volume 1, Chapter 1, Table 47.
- Bulk file opened 2026-12-31: `https://www.nass.usda.gov/sites/default/files/datasets/qs.census2022.txt.gz`.
- Quick Stats item: `PRACTICES, LAND USE, DRAINED BY TILE - ACRES`.
- National 2022 tile acres read from that file: 53,181,605.
- National 2022 ditch acres, same tables, item `PRACTICES, LAND USE, DRAINED BY ARTIFICIAL DITCHES - ACRES`: 42,894,717.

2017 values, used only as a sensitivity, come from `qs.census2017.txt.gz` and the 2017 Census Table 41 and Table 47. National 2017 tile acres: 55,604,663. National 2017 ditch acres: 43,943,451.

County rows are in `data/us_county_nass_drainage_AN_v1.csv`. National rows are in `data/us_nass_drainage_national_AN_v1.csv`. Withheld `(D)` cells are not imputed. A missing county row is not treated as zero acres.

Iowa is a check on the extract. The 99 Iowa county tile acres that are disclosed sum to 13,016,679, the Iowa total printed in the 2022 county Table 41.

Spatial sensitivity: Valayamkunnath, Barlage, Chen, Gochis, and Franz. 2020. Mapping of 30-meter resolution tile-drained croplands using a geospatial modeling approach. Scientific Data 7:257. doi:10.1038/s41597-020-00596-x. The opened TIFF is a 30 m binary map. It allocates 2017 census tile acres. It is older than the 2022 census and is not an independent observation of 2022 drainage, so it is not the default.

The first AgTile zonal file, `data/us_county_agtile_cropland_AN_v1.csv`, is not used. Large-window reprojection returned value 1 on every cultivated cell, while direct reads of the TIFF contain both 0 and 1. The corrected count is `data/us_county_agtile_cropland_AN_v2.csv`. For the same longitude and latitude, the AgTile projection and the CDL EPSG:5070 grid differ by 0 m in x and by 1,606,786.260577336 m in y. AgTile was sampled at the CDL cell centre after that shift.

## Correction

For each of the 3,028 counties with a computed v1 FR_Topo_US:

- known cropland acres = `dominant_known_cells` × 30 m × 30 m / 4046.8564224
- wet acres = v1 FR_Topo_US × known cropland acres
- drained acres = disclosed 2022 census tile acres
- v2 FR_Topo_US = max(0, wet acres − drained acres) / known cropland acres

If 2022 tile acres are withheld or absent, the v1 fraction is left unchanged.

This removes drained acres from the wet fraction and caps the fraction at zero. Census tile acres are farmland acres. They are not restricted to CDL cropland or to poorly drained soils. Where disclosed tile acres exceed the v1 wet acres, the fraction becomes zero. That happened in 1,105 of the corrected counties.

County results used by this note: `data/us_county_frtopo_drainage_AN_v4.csv`. `data/us_county_frtopo_drainage_AN_v3.csv` has the same primary fraction and an unused AgTile sensitivity from the first zonal pass.

## Coverage

Of the 3,028 counties:

- 2,032 have disclosed 2022 tile acres and were corrected
- 441 have withheld 2022 tile acres and were left at the v1 fraction
- 555 have no 2022 county tile row and were left at the v1 fraction

Disclosed 2022 tile acres on those 3,028 counties sum to 52,736,403. Mean v1 FR_Topo_US is 0.113768. Mean v2 FR_Topo_US is 0.058427.

Mean sensitivity fractions, not the primary value:

| Sensitivity | Mean FR_Topo_US | Counties with a computed sensitivity |
|---|---:|---:|
| 2017 tile acres | 0.056702 | 3,028 rows; missing sensitivity keeps the v2 primary in the soil check |
| 2022 ditch acres | 0.046401 | same rule |
| 2022 tile plus ditch acres | 0.029654 | tile and ditch acres can overlap |
| AgTile-US share of CDL cultivated cells | 0.061850 | 3,028 |

## Soil N2O consistency check

Same Liang dry-region rule as `docs/FR_TOPO_US_AN_v2.md`. Direct soil N2O from synthetic N, applied manure N, and non-rice crop residue is rescaled. Pasture N, rice, and indirect soil N2O are unchanged. 2,988 counties were adjusted.

Headline variant `D_allocated`. Ratio = ghgsim / EPA 2022. v1 is the drainage crosswalk in `docs/FR_TOPO_US_AN_v2.md`. v2 is this artificial-drainage correction. No arid term was added, so v2 plus arid terms equals v2.

| Piece | Before MMT | v1 MMT | v2 MMT | Before / EPA | v1 / EPA | v2 / EPA |
|---|---:|---:|---:|---:|---:|---:|
| Soil N2O | 82.385144 | 158.794302 | 135.679836 | 0.2833 | 0.5461 | 0.4666 |
| Direct soil N2O | 64.992826 | 141.401984 | 118.287518 | 0.2476 | 0.5387 | 0.4507 |
| Indirect soil N2O | 17.392318 | 17.392318 | 17.392318 | 0.6140 | 0.6140 | 0.6140 |

National soil ratio under the sensitivity columns, `D_allocated`:

| Column | Soil MMT | Soil / EPA |
|---|---:|---:|
| Primary, 2022 tile | 135.679836 | 0.4666 |
| 2017 tile | 135.525612 | 0.4660 |
| 2022 ditches | 134.735641 | 0.4633 |
| 2022 tile plus ditches | 124.488428 | 0.4281 |
| AgTile-US cropland share | 136.302284 | 0.4687 |

The tile-plus-ditch sensitivity is lower because adding the two census items can count the same acre twice. It is not the default.

National ratios by category, `D_allocated`. Enteric CH4, manure CH4, and manure N2O do not use FR_Topo. Their ratios stay 0.9511, 0.9153, and 0.9763. Soil and the in-scope total change:

| Variant | Soil N2O / EPA | Total in scope / EPA |
|---|---:|---:|
| Before FR_Topo | 0.2833 | 0.6041 |
| v1 drainage FR_Topo | 0.5461 | 0.7393 |
| v2 artificial drainage | 0.4666 | 0.6984 |
| v2 plus arid terms | 0.4666 | 0.6984 |

v2 plus arid terms equals v2 because no arid term was added. See `docs/ARID_SOIL_N2O_DIAGNOSIS_AN_v1.md`.

State ratios, `D_allocated`, soil N2O / EPA:

| State | Before | v1 | v2 |
|---|---:|---:|---:|
| AL | 0.7837 | 1.3234 | 1.2955 |
| AK | 1.4473 | 1.4473 | 1.4473 |
| AZ | 0.0545 | 0.0285 | 0.0263 |
| AR | 0.4738 | 1.2931 | 1.2057 |
| CA | 0.1915 | 0.3706 | 0.3012 |
| CO | 0.0969 | 0.0793 | 0.0745 |
| CT | 0.6686 | 0.7922 | 0.7859 |
| DE | 0.9704 | 2.1610 | 2.1159 |
| DC | — | — | — |
| FL | 0.2824 | 0.4470 | 0.4465 |
| GA | 0.6040 | 1.1752 | 1.1273 |
| HI | 1.5268 | 1.5268 | 1.5268 |
| ID | 0.1981 | 0.1073 | 0.1025 |
| IL | 0.3846 | 1.0917 | 0.7685 |
| IN | 0.7640 | 1.2755 | 0.9003 |
| IA | 0.2958 | 0.9163 | 0.7147 |
| KS | 0.1656 | 0.3039 | 0.3000 |
| KY | 0.6098 | 0.8293 | 0.7539 |
| LA | 0.5839 | 1.3871 | 1.3591 |
| ME | 0.4933 | 0.5142 | 0.5108 |
| MD | 0.7305 | 1.5580 | 1.4952 |
| MA | 1.0408 | 1.2018 | 1.1774 |
| MI | 0.4291 | 0.6586 | 0.4500 |
| MN | 0.2055 | 0.6259 | 0.4490 |
| MS | 0.4614 | 1.2632 | 1.2437 |
| MO | 0.2882 | 0.8322 | 0.7813 |
| MT | 0.0633 | 0.0389 | 0.0387 |
| NE | 0.1901 | 0.2936 | 0.2807 |
| NV | 0.0540 | 0.0890 | 0.0837 |
| NH | 0.4214 | 0.5156 | 0.5127 |
| NJ | 0.5597 | 0.9349 | 0.8933 |
| NM | 0.0379 | 0.0268 | 0.0265 |
| NY | 0.5166 | 0.5702 | 0.5488 |
| NC | 0.8191 | 1.9382 | 1.8676 |
| ND | 0.1701 | 0.2005 | 0.1867 |
| OH | 0.6555 | 1.0638 | 0.6897 |
| OK | 0.1400 | 0.2608 | 0.2586 |
| OR | 0.2791 | 0.1945 | 0.1552 |
| PA | 0.7046 | 0.9714 | 0.9451 |
| RI | 1.0146 | 0.8778 | 0.8756 |
| SC | 0.5096 | 1.2262 | 1.1421 |
| SD | 0.1411 | 0.1893 | 0.1721 |
| TN | 0.6884 | 0.9652 | 0.9381 |
| TX | 0.1390 | 0.1824 | 0.1813 |
| UT | 0.0821 | 0.0887 | 0.0712 |
| VT | 0.4853 | 0.5800 | 0.5763 |
| VA | 0.6521 | 0.9025 | 0.8880 |
| WA | 0.2129 | 0.1056 | 0.1012 |
| WV | 0.2993 | 0.3773 | 0.3660 |
| WI | 0.3488 | 0.5617 | 0.5327 |
| WY | 0.0979 | 0.0740 | 0.0634 |

NC, DE, and MD stay above the EPA soil total after the correction. The Corn Belt ratios move down: Iowa 0.9163 to 0.7147, Illinois 1.0917 to 0.7685, Indiana 1.2755 to 0.9003, Ohio 1.0638 to 0.6897, Minnesota 0.6259 to 0.4490.

State rows are in `data/us_state_soil_n2o_frtopo_AN_v4.csv`. National rows are in `data/us_state_soil_n2o_frtopo_national_AN_v4.csv`.
