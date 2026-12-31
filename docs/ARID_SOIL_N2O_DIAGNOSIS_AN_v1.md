# Arid-state soil N2O diagnosis (AN_v1)

Consistency check, not validation. Emission factors were not changed to match EPA.

## State comparison

EPA source: `AllStateGHGData90-22_v082924.xlsx`, sheet `Data by UNFCCC-IPCC Sectors`, column `Y2022`. The soil leaves in that workbook are cropland direct, cropland indirect, grassland direct, and grassland indirect. The workbook does not split synthetic N, manure, PRP, residue, or mineralization.

ghgsim source: `data/us_county_2006_vs_2019_AN_v2.csv.gz`, variant `D_allocated`, IPCC 2019, before the Liang FR_Topo adjustment. The same county file already counts PRP N. Cattle, swine, and poultry pasture N uses IPCC 2019 `EF3PRP_CPP`, 0.006 wet and 0.002 dry. Sheep, goats, horses, and mules use `EF3PRP_SO` 0.003, with all of that N on pasture, range, or paddock.

After the v1 drainage FR_Topo check, the nine states stayed well below EPA. After the v2 artificial-drainage correction they remain in that range. No arid term was added, so the v2 plus arid-terms ratios are the v2 ratios.

| State | EPA grassland direct Tg | EPA cropland direct Tg | ghgsim PRP MMT | ghgsim soil / EPA before FR_Topo | After v1 | After v2 |
|---|---:|---:|---:|---:|---:|---:|
| AZ | 3.042702 | 0.592502 | 0.059108 | 0.0545 | 0.0285 | 0.0263 |
| NM | 4.545828 | 0.629128 | 0.073537 | 0.0379 | 0.0268 | 0.0265 |
| MT | 6.505007 | 5.865063 | 0.136266 | 0.0633 | 0.0389 | 0.0387 |
| WY | 3.699869 | 1.240268 | 0.082647 | 0.0979 | 0.0740 | 0.0634 |
| CO | 3.449812 | 3.226248 | 0.164006 | 0.0969 | 0.0793 | 0.0745 |
| ID | 1.324367 | 2.949671 | 0.133562 | 0.1981 | 0.1073 | 0.1025 |
| WA | 0.946913 | 2.707865 | 0.097081 | 0.2129 | 0.1056 | 0.1012 |
| OR | 1.415273 | 1.661045 | 0.108605 | 0.2791 | 0.1945 | 0.1552 |
| UT | 1.171481 | 0.630542 | 0.047014 | 0.0821 | 0.0887 | 0.0712 |

In AZ, NM, WY, and UT, EPA grassland direct N2O is larger than EPA cropland direct N2O. ghgsim PRP in those states is small beside the EPA grassland total. The full state rows are in `data/us_arid_soil_n2o_diagnosis_AN_v1.csv`.

## National component split

The state workbook has no source-component split. The national split opened for this diagnosis is EPA 2025 Inventory Annex 3, Table A-180, Direct Soil N2O Emissions from Mineral Soils in Cropland, and Table A-181, Direct Soil N2O Emissions from Mineral Soils in Grassland. Both tables publish components through 2020. The note on each table says emissions for 2021 to 2023 are mostly estimated with a data splicing method. 2022 component cells were not read from those tables.

2020 cropland mineral-soil direct N2O, Table A-180, MMT CO2 Eq.:

| Component | 2020 |
|---|---:|
| Total | 179.6 |
| Tier 3 inorganic N fertilizer | 53.8 |
| Tier 3 managed manure | 7.6 |
| Tier 3 crop residue N | 34.7 |
| Tier 3 mineralization of SOM and asymbiotic N fixation | 64.3 |
| Tier 1 inorganic N fertilizer | 9.4 |
| Tier 1 managed manure | 6.7 |
| Tier 1 other organic amendments | 0.1 |
| Tier 1 crop residue N | 2.9 |

2020 grassland mineral-soil direct N2O, Table A-181, MMT CO2 Eq.:

| Component | 2020 |
|---|---:|
| Total | 78.5 |
| Tier 3 inorganic N fertilizer | does not exceed 0.05 |
| Tier 3 managed manure | does not exceed 0.05 |
| Tier 3 pasture, range, and paddock N | 7.4 |
| Tier 3 grass residue N | 28.2 |
| Tier 3 mineralization of SOM and asymbiotic N fixation | 36.2 |
| Tier 1 pasture, range, and paddock N | 6.3 |
| Tier 1 treated sewage sludge | 0.4 |

ghgsim national `D_allocated` IPCC 2019 soil N2O before FR_Topo, direct plus indirect, MMT:

| ghgsim source | Direct | Indirect | Direct + indirect |
|---|---:|---:|---:|
| Synthetic N | 40.513191 | 7.954253 | 48.467444 |
| Manure N applied | 6.674938 | 3.694033 | 10.368971 |
| PRP | 5.078310 | 3.719852 | 8.798162 |
| Crop residue, annual crops in the county run | 12.726387 | 2.024180 | 14.750567 |
| F_SOM | 0 | 0 | 0 |
| Grass or hay residue | 0 | 0 | 0 |

National ghgsim PRP, 8.798 MMT, is the same order as EPA 2020 grassland PRP, 7.4 + 6.3 = 13.7 MMT. It is not the same order as EPA 2020 grassland direct N2O, 78.5 MMT. The large grassland components in Table A-181 are grass residue N and mineralization of SOM plus asymbiotic fixation.

## Terms not added

IPCC 2019 Refinement Volume 4 Chapter 11 includes F_PRP. ghgsim already counts it.

The same chapter counts perennial forage residue N only during forage or pasture renewal. Equation 11.6 uses FracRenew, equal to 1/X where pastures are renewed every X years. No US renewal interval was opened, so hay and grass residue were not added. Table 11.1a gives alfalfa and non-legume hay residue factors, and those factors were not applied without a cited FracRenew.

F_SOM in Equation 11.8 is N mineralized from loss of soil carbon through land-use or management change. It is not the DayCent quantity labeled mineralization of SOM and asymbiotic N fixation. No county or state land-use soil-carbon loss series was opened, so F_SOM was not estimated. Using the EPA DayCent total as F_SOM would copy the comparison target.

Because neither term was added, the component gap after this diagnosis is the same as the gap before it. The drainage correction changes the Liang dry EF on cropland N inputs. It does not add grassland residue or F_SOM.

## Remaining gap

The arid-state soil ratios stay between 0.0263 and 0.1552 after the v2 drainage correction. The opened EPA tables attribute most national grassland direct N2O to grass residue and SOM mineralization plus asymbiotic fixation. Those two EPA components are not IPCC Tier 1 F_PRP, and they were not converted into ghgsim emissions.
