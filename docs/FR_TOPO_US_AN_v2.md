# US county FR_Topo drainage crosswalk (AN_v2)

This note records a named ghgsim option, `HOLOS.N2O.fr_topo_us_drainage_v1`. It is not a published Liang or Rochette value. `docs/FR_TOPO_US_AN_v1.md` stays as the earlier record, in which no county FR_Topo was assigned.

## Definition

FR_Topo_US is the fraction of a county's CDL cultivated cells that fall on SSURGO map units whose dominant drainage class is poorly drained or very poorly drained.

Choices:

- Spatial unit: Census county. The national run used the 2022 TIGER county file. Connecticut county FIPS in the dry-county list are absent from that 2022 file, which uses planning-region identifiers. The eight Connecticut counties were computed from the 2021 Census county file and written to `data/us_county_frtopo_drainage_AN_v2.csv`. `data/us_county_frtopo_drainage_AN_v1.csv` keeps the 2022-boundary result, with those eight counties blank.
- Cropland: NASS CDL 2022 cultivated classes already listed in `scripts/derive_fr_topo_us_AN_v1.py`. Class 61 fallow and class 176 grass/pasture are excluded.
- Soils: SoilWeb gSSURGO mukey coverage, FY2027, 30 m, EPSG:5070, resampled to the CDL grid with nearest neighbour. Drainage and component percent come from USDA Soil Data Access.
- Dominant class: the drainage class of the component with the largest `comppct_r`. A tie between different drainage classes leaves that map unit out of the numerator and the denominator.
- Primary fraction: poorly plus very poorly drained cropland cells, divided by cropland cells with a unique dominant drainage class.
- Sensitivity, not the primary value: the same fraction after adding somewhat poorly drained. This is the US class nearest Liang's imperfectly drained lowland language. It is not treated as identical to the Canadian imperfect class.
- Hydric variant: cropland cells whose dominant component hydric rating is Yes.
- Component-weighted share: the mean, over cropland cells with component data, of the component-percent share that is poorly or very poorly drained.

Liang et al. 2020 defines FR_Topo as the fraction of lowland soil, described as imperfectly and poorly drained soils in concave lower positions. The drainage crosswalk uses that drainage language. It does not reproduce the MacMillan landform segmentation.

## Canada check

Published ecodistrict Ftopo or FR_Topo numbers were not present in the Rochette et al. 2008 or Liang et al. 2020 texts opened for this check. Correlation and bias against a published numeric table are therefore not reported.

The same drainage definition was applied to Soil Landscapes of Canada v3.2 and compared with the published landform rule in Rochette et al. 2008 Part II Table 1, applied to the SLC v3.2 landscape segmentation table:

- Hummocky and Ridged: depressions plus half of the lower segment
- Level, Rolling, Terraced, Undulating: depressions only
- Inclined dissected and Steep: none

Rochette Ftopo also multiplies that wet fraction by the cultivated share. The cultivated share was not computed, because the census allocation used by Rochette was not opened. The landform quantity compared here is Pwet.

Drainage codes are from the CanSIS Soil Name Table page opened 2026-12-31: P poorly, VP very poorly, I imperfectly.

Region screens are ghgsim geographic windows, not published Ftopo units:

- Red River Valley: Manitoba polygons with centroid longitude -98.2 to -96.5 and latitude 49.0 to 50.5
- Southern Prairies: Alberta, Saskatchewan, and Manitoba polygons with centroid latitude at or south of 52.0
- Southern Ontario: Ontario polygons with centroid latitude at or south of 45.5

| Group | Ecodistricts | Drainage definition | Pearson correlation with landform Pwet | Mean drainage minus landform Pwet | Mean landform Pwet | Mean drainage |
|---|---:|---|---:|---:|---:|---:|
| All ecodistricts | 388 | poorly + very poorly | 0.1153 | 0.048245 | 0.120791 | 0.169036 |
| All ecodistricts | 388 | imperfect + poorly + very poorly | 0.0283 | 0.152160 | 0.120791 | 0.272951 |
| Red River Valley screen | 9 | poorly + very poorly | 0.7991 | 0.139614 | 0.113746 | 0.253360 |
| Red River Valley screen | 9 | imperfect + poorly + very poorly | -0.1909 | 0.709600 | 0.113746 | 0.823346 |
| Southern Prairies screen | 131 | poorly + very poorly | 0.0733 | -0.019171 | 0.138900 | 0.119728 |
| Southern Prairies screen | 131 | imperfect + poorly + very poorly | -0.0894 | 0.093171 | 0.138900 | 0.232071 |
| Southern Ontario screen | 32 | poorly + very poorly | -0.0368 | 0.183972 | 0.122359 | 0.306331 |
| Southern Ontario screen | 32 | imperfect + poorly + very poorly | -0.1159 | 0.446214 | 0.122359 | 0.568573 |

Ecodistrict rows are in `data/canada_ecodistrict_drainage_landform_AN_v1.csv`. The summary is in `data/canada_drainage_landform_comparison_AN_v1.csv`.

## Coverage

Dry counties are the 3,041 counties with May-October Hargreaves P/PE below 1 in `data/us_dry_county_frtopo_gap_AN_v1.csv`.

`data/us_county_frtopo_drainage_AN_v2.csv` assigns a computed FR_Topo_US to 3,028 of those counties, covering 48 states and DC. The mean primary value is 0.113768. The minimum is 0.0 and the maximum is 0.987701. The mean sensitivity value, adding somewhat poorly drained, is 0.245826.

Not computed:

- Alaska, 10 dry counties: Bethel, Bristol Bay, Denali, Fairbanks North Star, Kusilvak, Nome, North Slope, Northwest Arctic, Southeast Fairbanks, Yukon-Koyukuk. The 2022 CDL grid does not cover Alaska.
- Hawaii, 3 dry counties: Honolulu, Kalawao, Maui. The 2022 CDL grid does not cover Hawaii.

## Soil N2O consistency check

Liang dry-region EF, opened text: `EF_Topo = EF_CT(PE) * FR_Topo + EF_CT(P) * (1 - FR_Topo)`, with `EF_CT = exp(0.00558 * moisture_mm - 7.7)`.

Applied only where FR_Topo_US was computed and May-October Hargreaves P/PE is below 1. Direct soil N2O from synthetic N, applied manure N, and non-rice crop residue was rescaled from the IPCC 2019 EF1 used in the county run. Pasture N, rice, and indirect soil N2O were left unchanged. The Holos winter correction and RF factors were not applied.

2,988 counties were adjusted. Forty counties with a computed FR_Topo_US had no `D_allocated` direct soil row.

Headline variant `D_allocated`. Ratio = ghgsim / EPA 2022.

| Piece | Before MMT | After MMT | Before / EPA | After / EPA |
|---|---:|---:|---:|---:|
| Soil N2O | 82.385144 | 158.794302 | 0.2833 | 0.5461 |
| Direct soil N2O | 64.992826 | 141.401984 | 0.2476 | 0.5387 |
| Indirect soil N2O | 17.392318 | 17.392318 | 0.6140 | 0.6140 |

The national ratio rose because the Liang dry EF is often larger than the IPCC 2019 dry EF1 of 0.005 used in the county run. Across the 3,028 counties with a computed FR_Topo_US, the Liang dry EF had median 0.015698, mean 0.016364, minimum 0.000521, and maximum 0.077171. 84.1 percent of those counties had a Liang dry EF above 0.005, and 71.1 percent had a Liang dry EF above 0.01.

State ratios, `D_allocated`, soil N2O / EPA:

| State | Before | After |
|---|---:|---:|
| AL | 0.7837 | 1.3234 |
| AK | 1.4473 | 1.4473 |
| AZ | 0.0545 | 0.0285 |
| AR | 0.4738 | 1.2931 |
| CA | 0.1915 | 0.3706 |
| CO | 0.0969 | 0.0793 |
| CT | 0.6686 | 0.7922 |
| DE | 0.9704 | 2.1610 |
| DC | — | — |
| FL | 0.2824 | 0.4470 |
| GA | 0.6040 | 1.1752 |
| HI | 1.5268 | 1.5268 |
| ID | 0.1981 | 0.1073 |
| IL | 0.3846 | 1.0917 |
| IN | 0.7640 | 1.2755 |
| IA | 0.2958 | 0.9163 |
| KS | 0.1656 | 0.3039 |
| KY | 0.6098 | 0.8293 |
| LA | 0.5839 | 1.3871 |
| ME | 0.4933 | 0.5142 |
| MD | 0.7305 | 1.5580 |
| MA | 1.0408 | 1.2018 |
| MI | 0.4291 | 0.6586 |
| MN | 0.2055 | 0.6259 |
| MS | 0.4614 | 1.2632 |
| MO | 0.2882 | 0.8322 |
| MT | 0.0633 | 0.0389 |
| NE | 0.1901 | 0.2936 |
| NV | 0.0540 | 0.0890 |
| NH | 0.4214 | 0.5156 |
| NJ | 0.5597 | 0.9349 |
| NM | 0.0379 | 0.0268 |
| NY | 0.5166 | 0.5702 |
| NC | 0.8191 | 1.9382 |
| ND | 0.1701 | 0.2005 |
| OH | 0.6555 | 1.0638 |
| OK | 0.1400 | 0.2608 |
| OR | 0.2791 | 0.1945 |
| PA | 0.7046 | 0.9714 |
| RI | 1.0146 | 0.8778 |
| SC | 0.5096 | 1.2262 |
| SD | 0.1411 | 0.1893 |
| TN | 0.6884 | 0.9652 |
| TX | 0.1390 | 0.1824 |
| UT | 0.0821 | 0.0887 |
| VT | 0.4853 | 0.5800 |
| VA | 0.6521 | 0.9025 |
| WA | 0.2129 | 0.1056 |
| WV | 0.2993 | 0.3773 |
| WI | 0.3488 | 0.5617 |
| WY | 0.0979 | 0.0740 |

Alaska and Hawaii are unchanged because no FR_Topo_US was computed. DC has no county Tier 1 result. State rows are also in `data/us_state_soil_n2o_frtopo_AN_v3.csv`. The earlier soil check without Connecticut is in the AN_v2 soil files.
