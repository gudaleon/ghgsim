# US county FR_Topo Coastal Plain ditch correction (AN_v4)

Named option `HOLOS.N2O.fr_topo_us_drainage_v3`. Earlier options stay in `docs/FR_TOPO_US_AN_v2.md` and `docs/FR_TOPO_US_AN_v3.md`.

## Rule

Census tile acres and ditch acres can describe the same land. The census tables opened for this check do not report the overlap. The drained area is therefore at least the larger of the two disclosed values and at most their sum. The primary rule subtracts the larger value, not the sum.

- Outside the Coastal Plain, the county keeps the v2 result, which subtracts disclosed 2022 tile acres only.
- On the Coastal Plain, the correction subtracts the larger of disclosed 2022 tile acres and disclosed 2022 ditch acres. If only one item is disclosed, that item is used.
- The fraction is `max(0, wet acres - drained acres) / known cropland acres`, the same acre formula as v2.
- Withheld `(D)` cells are not imputed.

Coastal Plain counties are those with at least half of their polygon area in USGS province `COASTAL PLAIN`. Source: Fenneman and Johnson, 1946, Physiographic divisions of the conterminous U.S., USGS data release, doi:10.5066/P9B1S3K8, shapefile `physio_shp.zip`. The USGS purpose statement says the primary use is regional and national data display rather than specific local data analysis, because the coverage was automated from a 1:7,000,000-scale map. The province includes the Embayed, Sea Island, Floridian, East Gulf Coastal Plain, Mississippi Alluvial Plain, and West Gulf Coastal Plain sections.

604 of the 3,041 FR_Topo counties are classified as Coastal Plain. County rows are in `data/us_county_coastal_plain_AN_v1.csv`. The FR_Topo file is `data/us_county_frtopo_drainage_AN_v5.csv`.

Sensitivities, not the primary value:

- National max: subtract max(tile, ditch) in every county.
- Coastal ditch only: on the Coastal Plain, subtract disclosed ditch acres and ignore tile. Elsewhere keep v2.

## Soil N2O consistency check

Same Liang dry-region rule as the earlier soil checks. `D_allocated`. Ratio = ghgsim / EPA 2022.

| Version | Soil MMT | Soil / EPA |
|---|---:|---:|
| v1 natural drainage | 158.794302 | 0.5461 |
| v2 tile | 135.679836 | 0.4666 |
| v3 Coastal Plain max(tile, ditch) | 127.799533 | 0.4395 |
| Sensitivity, national max | 122.226387 | 0.4203 |
| Sensitivity, Coastal Plain ditch only | 127.822765 | 0.4396 |

Focus states, soil N2O / EPA:

| State | v1 | v2 | v3 |
|---|---:|---:|---:|
| NC | 1.9382 | 1.8676 | 1.7563 |
| DE | 2.1610 | 2.1159 | 1.6533 |
| MD | 1.5580 | 1.4952 | 1.2351 |
| VA | 0.9025 | 0.8880 | 0.8813 |
| SC | 1.2262 | 1.1421 | 1.0630 |
| GA | 1.1752 | 1.1273 | 1.0931 |
| AL | 1.3234 | 1.2955 | 1.2745 |
| MS | 1.2632 | 1.2437 | 0.8340 |
| LA | 1.3871 | 1.3591 | 0.9213 |
| AR | 1.2931 | 1.2057 | 0.7979 |

NC, DE, MD, SC, GA, and AL remain above 1 after v3. MS, LA, and AR fall below 1. State rows are in `data/us_state_soil_n2o_frtopo_AN_v5.csv`. National rows are in `data/us_state_soil_n2o_frtopo_national_AN_v5.csv`. Sensitivity rows are in `data/us_soil_n2o_frtopo_sensitivity_AN_v3.csv`.
