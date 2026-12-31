# US county FR_Topo derivation (AN_v1)

Alex approved deriving a US county topography factor because Rochette et al. 2008 and Liang et al. 2020 publish Canadian values, not US county values. This note records the method, the data that were pulled, and why no county FR_Topo was assigned.

No FR_Topo number in this file is invented. The Rochette missing-landform default of 5% was not applied to US counties. That default is stated for a few Canadian ecodistricts with missing landform data.

## Published method

Rochette et al. 2008, companion inventory paper, Can. J. Soil Sci. 88, opened text:

- Ftopo is the fraction of cultivated land occupied by lower landscape positions where soil moisture is likely to remain high.
- Ftopo = Pwet × Pcult.
- Pwet comes from DEM landform extents following MacMillan and Pettapiece 2000.
- Category 1 landforms (Hummocky; Knob and Kettle; Ridged): Pwet = depression extent + half of lower-slope extent.
- Category 2 landforms (Undulating; Level; Rolling; Inclined; Terraced): Pwet = depression extent only.
- Pcult is the cultivated share of the landform.
- Missing landform: Ftopo default 5%, used for a few Canadian ecodistricts.

Liang et al. 2020, Nutr. Cycl. Agroecosyst. 117:145-167, DOI 10.1007/s10705-020-10058-w, opened text:

- FR_Topo is the fraction of lowland soil in the spatial unit.
- Lowland soils are described as imperfectly and poorly drained, with mottles, in concave lower positions where soils are likely to be saturated.
- The landscape fraction differs among landform types and uses the MacMillan and Pettapiece DEM segmentation and Soil Landscapes of Canada.
- Dry regions, P/PE <= 1: EF_Topo = EF_CT(PE) × FR_Topo + EF_CT(P) × (1 − FR_Topo).
- Humid regions, P/PE > 1: the topography correction is not applied.

MacMillan and Pettapiece 2000, AAFC Technical Bulletin 2000-2E, opened text: the operational landform segmentation is a fuzzy classification of 15 facets from slope, curvature, and relative position. The bulletin says hard Boolean thresholds had to be adjusted by location. This derivation does not replace that fuzzy model with a new threshold.

## US data choices

| Candidate | Source pulled | Role | Why it is not FR_Topo |
|---|---|---|---|
| County boundary | Census TIGER 2022 county shapefile | Spatial unit | Boundary only |
| Dry-county list | `data/us_dry_county_frtopo_gap_AN_v1.csv` | 3,041 counties with May-October Hargreaves P/PE < 1 | Climate flag only |
| SSURGO drainage class, hydrologic group, hydric rating | USDA Soil Data Access, tables `component` and `mupolygon` | Soil covariates named by Liang's drainage language. Hydrologic group is `component.hydgrp` | Liang also requires mottles and concave lower positions. No published crosswalk from US drainage class to Canadian imperfect drainage was applied. A drainage or hydrologic-group fraction is not FR_Topo. |
| USGS 3DEP 1 arc-second DEM | `USGS_1_n42w094_20221218.tif` and `USGS_1_n42w093_20221218.tif`, mosaicked | Mean slope covariate for the four counties, which lie inside that mosaic | Slope is not a MacMillan facet and is not Pwet |
| NASS CDL 2022, 30 m | National CDL GeoTIFF, EPSG:5070 | Cropland covariate. Crop codes are the NASS CDL legend classes opened 2026-12-31. Class 61 fallow is reported separately. Class 176 grass/pasture is excluded | Pcult alone is not Ftopo. Rochette multiplies Pwet by Pcult |
| NLCD | Not pulled | CDL was used for the cropland restriction | Same limit as CDL |
| NHDPlus topographic wetness index | Not computed | A wetness index needs a published wet-area rule before it can become FR_Topo | No such rule was opened |

## What was computed

Script: `scripts/derive_fr_topo_us_AN_v1.py`.

The script writes `fr_topo` blank and `fr_topo_status=not_assigned`.

Coverage is in `data/us_county_frtopo_AN_v1.csv`. Four dry Iowa counties were processed: Polk 19153, Warren 19181, Marion 19125, and Jasper 19099. The other 3,037 dry counties were not processed. National 3DEP 1 arc-second coverage is a large set of 1-degree tiles, and the MacMillan segmentation was not implemented. SSURGO geometry requests for one county are public, but the intersection function returns map-unit keys without intersection area, so area weights require downloading each map-unit polygon. One county took on the order of ten minutes at one map unit per request.

SSURGO intersection area matched the projected county area to within 0.0001 percent in each of the four counties. Drainage-class fractions and hydrologic-group fractions each sum to 1 after rounding. Those fractions are covariates.

| County | FIPS | P/PE | SSURGO hydric Yes | Poorly + very poorly drained | Hydrologic group D | Mean slope, degrees | CDL crop-legend fraction | CDL fallow class 61 | FR_Topo |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Polk | 19153 | 0.813 | 0.259495 | 0.259744 | 0.006389 | 2.0043 | 0.386053 | 0.000002 | not assigned |
| Warren | 19181 | 0.816 | 0.204105 | 0.203286 | 0.294659 | 3.5826 | 0.359304 | 0.000011 | not assigned |
| Marion | 19125 | 0.813 | 0.150637 | 0.149619 | 0.258369 | 3.5644 | 0.405869 | 0.000001 | not assigned |
| Jasper | 19099 | 0.824 | 0.148285 | 0.144126 | 0.084740 | 3.1631 | 0.679155 | 0.000004 | not assigned |

Poorly plus very poorly drained is the sum of the two SSURGO drainage-class fractions in the CSV. It is not FR_Topo. Dual hydrologic groups such as C/D are stored separately and are not added into the D column. CDL crop-legend fraction uses the opened NASS legend codes listed in the script. Class 176 grass/pasture is excluded. Class 61 fallow is the separate column.

## Data still needed before a county FR_Topo can be assigned

1. An implementation of the MacMillan and Pettapiece fuzzy landform segmentation, or a published US landform product that reports depression and lower-slope extents.
2. A US landform class that can be placed in Rochette Category 1 or Category 2, or a published reason to use one rule for every county.
3. SSURGO or another soil source with mottle or redoximorphic features, if the Liang lowland definition is the one used.
4. A published crosswalk if US drainage classes are to stand in for Canadian imperfect and poor drainage.
5. 3DEP coverage for every dry county, not only the two Iowa tiles used here.
6. A decision on whether Pcult is the CDL crop-legend share, the crop-plus-fallow share, or cropland plus pasture.
7. SSURGO map-unit polygons, or an equivalent area source, for the remaining 3,037 dry counties, if covariates are to be repeated nationally. That pull still would not assign FR_Topo.

## Soil N2O consistency check

The state soil N2O check uses the existing county Tier 1 results. Those results do not use FR_Topo. Because no county FR_Topo was assigned, the Liang dry-region EF was not applied. The rerun is labelled a consistency check, not validation.

Script: `scripts/compare_us_state_soil_n2o_frtopo_AN_v1.py`.
Outputs: `data/us_state_soil_n2o_frtopo_AN_v1.csv` and `data/us_state_soil_n2o_frtopo_national_AN_v1.csv`.
Headline variant: `D_allocated`. IPCC 2019 county results against EPA 2022. 50 states. FR_Topo assigned for 0 of 4 derived counties.

| Piece | ghgsim 2019 MMT | EPA 2022 Tg | ghgsim / EPA |
|---|---:|---:|---:|
| Soil total | 82.385144 | 290.800366 | 0.2833 |
| Direct | 64.992826 | 262.476265 | 0.2476 |
| Indirect | 17.392318 | 28.324101 | 0.6140 |

These ratios match the previous state consistency check. They are unchanged because FR_Topo was not assigned and the Liang dry-region EF was not applied.
