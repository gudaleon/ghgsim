# NC, DE, and MD soil N2O driver check (AN_v1)

Consistency check, not validation. EPA state nitrogen inputs were not available in the opened files.

## What was opened

- EPA state workbook `AllStateGHGData90-22_v082924.xlsx`, sheet `Data by UNFCCC-IPCC Sectors`, column `Y2022`. Soil leaves are cropland and grassland, direct and indirect. There is no synthetic N, manure N, or residue N input by state.
- EPA 2025 Inventory Annex 3, Table A-176, Sources of Soil Nitrogen, national, year 2020. The table note says most activity data for 2021 to 2023 were not compiled and a data splicing method was used. No state N-input table was found in the annex pages opened for this check.

ghgsim N inputs were recovered from IPCC 2019 direct soil N2O in `data/us_county_2006_vs_2019_AN_v2.csv.gz`, variant `D_allocated`, before the Liang adjustment. Rows are in `data/us_nc_de_md_soil_driver_AN_v1.csv`. National recovered N is in `data/us_national_soil_n_inputs_AN_v1.csv`.

## Ratios

| State | Before FR_Topo | v1 | v2 | v3 | EPA cropland direct Tg | EPA grassland direct Tg |
|---|---:|---:|---:|---:|---:|---:|
| NC | 0.8191 | 1.9382 | 1.8676 | 1.7563 | 2.026999 | 0.454532 |
| DE | 0.9704 | 2.1610 | 2.1159 | 1.6533 | 0.206469 | 0.013617 |
| MD | 0.7305 | 1.5580 | 1.4952 | 1.2351 | 0.534103 | 0.116368 |

Before FR_Topo, none of the three states exceeds EPA soil N2O. The overshoot appears after the Liang dry emission factor. Every NC, DE, and MD county in the FR_Topo list has May-October Hargreaves P/PE below 1, so the Liang dry rule is applied in those counties.

## Nitrogen and poultry

Recovered ghgsim N, thousand tonnes, and IPCC 2019 direct soil N2O before Liang, MMT:

| State | Synthetic N kt | Manure N applied kt | Crop residue N kt | PRP N kt | Direct synthetic MMT | Direct manure MMT | Direct residue MMT | Direct PRP MMT | Poultry share of manure-management N2O |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NC | 162.870 | 180.342 | 69.397 | 35.762 | 1.012680 | 0.445489 | 0.170522 | 0.077180 | 0.3732 |
| DE | 19.051 | 24.889 | 12.115 | 0.579 | 0.095317 | 0.059532 | 0.028312 | 0.000854 | 0.9391 |
| MD | 55.848 | 34.731 | 32.003 | 7.386 | 0.258316 | 0.076297 | 0.073824 | 0.015930 | 0.5624 |

The poultry share is broilers, layers, pullets, and turkeys divided by manure-management N2O. The county soil file stores applied manure N as one category, so this share is not the share of manure N applied to soils.

In all three states, direct soil N2O from synthetic N is larger than direct soil N2O from applied manure. Delaware manure-management N2O is mostly poultry, and Delaware applied-manure N is larger than synthetic N, but the direct soil emission from synthetic N is still larger because the wet synthetic EF1 is 0.016 and the wet other-N EF1 is 0.006.

The Liang adjustment rescales synthetic N, applied manure N, and non-rice crop residue. In NC those sources are 1.628687 MMT of direct soil N2O before Liang. PRP, which Liang does not rescale, is 0.077183 MMT. The same pattern holds in DE and MD.

National recovered ghgsim N, compared with EPA Table A-176 for 2020, thousand tonnes N:

| Source | ghgsim | EPA 2020 |
|---|---:|---:|
| Synthetic fertilizer N | 11821.518 | 11215 |
| Managed manure N applied | 2950.957 | 2997 |
| Crop residue N | 5776.082 | 6531 |
| PRP N | 4095.863 | 4003 |
| Grass residue N | 0 | 11149 |
| Mineralization of SOM and asymbiotic fixation | 0 | 25784 |

The years differ. This national comparison does not identify a state manure-allocation error in NC, DE, or MD.

## Conclusion

The NC, DE, and MD overshoot is produced by the Liang dry emission factor applied to synthetic N, applied manure N, and crop residue. It is not present in the IPCC 2019 county result before that adjustment. Poultry is a large share of Delaware manure-management N2O, and applied manure N is material in all three states, but the opened EPA files do not provide state N inputs that would show a manure-allocation difference from EPA. Ditch drainage lowers the three ratios and does not remove the overshoot.
