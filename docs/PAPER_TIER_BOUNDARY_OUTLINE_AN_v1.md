# Paper outline: Tier boundary and state soil N2O (AN_v1)

This is an outline, not a manuscript. Every number below is taken from a repo file. A sentence marked **Hypothesis** is not a result.

## Working thesis

**Hypothesis.** The state gap between IPCC Tier 1/2 and EPA Tier 3 DayCent soil N2O is mostly a boundary difference: grass residue, soil organic matter mineralization, and asymbiotic nitrogen fixation are counted by DayCent and are not counted by the ghgsim Tier 1 county run. Topography and drainage correction close most of the cropland gap and none of the grassland gap.

What the repo currently supports, and what it does not:

- Supported as a result: ghgsim does not estimate grass residue N or mineralization of soil organic matter plus asymbiotic fixation. EPA 2025 Annex Table A-176, year 2020, reports those national inputs as 11,149 and 25,784 kt N. Source: `data/us_national_soil_n_inputs_AN_v1.csv`.
- Supported as a result: in AZ, NM, WY, and UT, EPA grassland soil N2O is more than half of EPA soil N2O, and ghgsim soil N2O before FR_Topo is 0.0545, 0.0379, 0.0979, and 0.0821 of EPA. After v3 those ratios are 0.0263, 0.0265, 0.0634, and 0.0712. Sources: `data/us_arid_soil_n2o_diagnosis_AN_v1.csv`, `data/us_state_soil_n2o_breakdown_AN_v4.csv`, and `data/us_state_soil_n2o_frtopo_AN_v5.csv`.
- Not supported as a result: "closes most of the cropland gap." ghgsim county results have no cropland or grassland label. Dividing ghgsim soil N2O by EPA cropland soil N2O is not a cropland consistency ratio. Those quotients are reported below only to show the size of the EPA cropland total. National soil N2O / EPA is 0.2833 before FR_Topo and 0.4395 after v3.
- Not supported as a result: "none of the grassland gap." The Liang and drainage corrections leave PRP unchanged, and the arid-state ratios stay far below 1 after v3. A grassland ratio for ghgsim was not computed.

## (a) Literature novelty check

Searches opened for this outline found prior comparisons of IPCC emission-factor methods with process models. They did not find a paper that reports the same 2022 50-state comparison of IPCC 2019 county Tier 1 results, with a US tile and ditch drainage correction, against EPA state cropland and grassland soil N2O. That search limit is not proof that no such paper exists.

Already published:

- Del Grosso, Mosier, Parton, and Ojima. 2005. DAYCENT model analysis of past and contemporary soil N2O and net greenhouse gas flux for major crops in the USA. Soil and Tillage Research 83:9-24. doi:10.1016/j.still.2005.02.007. The opened abstract says DAYCENT and the IPCC emission-factor method were compared with measured fluxes, and that the national DAYCENT simulation of total N2O emission was similar to 25 percent lower than estimated using the emission-factor method.
- Del Grosso et al. 2006. DAYCENT national-scale simulations of nitrous oxide emissions from cropped soils in the United States. Journal of Environmental Quality 35:1451-1460. doi:10.2134/jeq2005.0160. The opened abstract says the 2005 EPA inventory used DAYCENT for major crops at county resolution and IPCC emission factors for the approximately 14 percent of cropped land not simulated by DAYCENT. The opened text also says national direct soil N2O from DAYCENT/IPCC was approximately 31 percent lower than IPCC 1997 methodology alone, and it reports state-level comparisons of DAYCENT/IPCC with DNDC.
- Del Grosso, Ogle, Parton, and Breidt. 2010. Estimating uncertainty in N2O emissions from U.S. cropland soils. Global Biogeochemical Cycles 24:GB1009. doi:10.1029/2009GB003544. DayCent cropland N2O uncertainty, not a state Tier 1 versus EPA comparison.
- Ogle, Breidt, Easter, Williams, and Paustian. 2007. An empirically based approach for estimating uncertainty associated with modelling carbon sequestration in soils. Ecological Modelling 205:453-463. doi:10.1016/j.ecolmodel.2007.03.007. This paper is about Century soil carbon uncertainty. Del Grosso et al. 2010 cite it as the method later applied to DayCent N2O. It is not itself a soil N2O Tier comparison.
- Hutchinson et al. 2007. Estimates of direct nitrous oxide emissions from Canadian agroecosystems and their uncertainties. Canadian Journal of Soil Science 87:141-152. doi:10.4141/s06-066. The opened abstract compares a revised IPCC method with DNDC for Canada, 1981-2001, and reports provincial totals.
- Rochette et al. 2008. Estimation of N2O emissions from agricultural soils in Canada. I and II. Canadian Journal of Soil Science 88:641-654 and 88:655-669. doi:10.4141/cjss07025 and doi:10.4141/cjss07026. Canada Tier II methodology and the 1990-2005 inventory. These papers are not a DayCent comparison.
- Leip, Busto, and Winiwarter. 2011. Developing spatially stratified N2O emission factors for Europe. Environmental Pollution 159:3223-3232. doi:10.1016/j.envpol.2010.11.024. The opened abstract compares DNDC-Europe fertilizer-induced emissions with IPCC Tier 1 factors.
- Leip et al. 2005. The quality of European (EU-15) greenhouse gas inventories from agriculture. Environmental Sciences 2:177-192. doi:10.1080/15693430500393177. A methods review. The opened text says most EU-15 soil N2O estimates used IPCC defaults.
- Xu et al. 2021. Magnitude and uncertainty of nitrous oxide emissions from North America based on bottom-up and top-down approaches. Geophysical Research Letters. doi:10.1029/2021GL095264. The opened abstract says US agricultural emissions from the bottom-up synthesis are comparable to the EPA inventory, which includes IPCC Tier 1 and Tier 3 estimates.
- EPA. Methodology Report 4: Agriculture. https://www.epa.gov/system/files/documents/2023-09/Methodology-Report-4-Agriculture.pdf. The opened text says EPA compiles state-level N2O from agricultural soil management with the same methods as the national Inventory, and that those methods include DayCent simulations and IPCC methods. The same section lists mineral nitrogen from decomposition of soil organic matter and plant litter, and from asymbiotic fixation, as sources of direct soil N2O.

What is already published: national comparisons of IPCC emission factors with DayCent, a state-level comparison of the hybrid DAYCENT/IPCC cropped-soil estimate with DNDC, the EPA method that combines DayCent with Tier 1 for the national and state inventories, Canada IPCC-versus-DNDC and Tier II inventory papers, a European DNDC-versus-Tier 1 comparison, and uncertainty methods for those estimates.

What is new in this repo, if the literature search holds: a 2022 50-state consistency check of one IPCC 2019 county Tier 1 implementation against the EPA state workbook, with explicit accounting of grass residue and mineralization plus asymbiotic fixation as terms the county run does not estimate, and with FR_Topo drainage corrections that use SSURGO drainage plus census tile and ditch acres. Del Grosso et al. 2006 already compared a hybrid DayCent/IPCC result with another process model at state level. This repo check is against the EPA state workbook, and it is a consistency check, not a validation against measurements.

## (b) Research questions, methods, and figures

Research questions:

1. How large is the 2022 state soil N2O gap between the IPCC 2019 county run and EPA?
2. How much of that gap remains after FR_Topo, tile drainage, and Coastal Plain ditch drainage?
3. Which EPA nitrogen sources are absent from the county run?
4. In NC, DE, and MD, does the overshoot come from nitrogen inputs or from the Liang dry emission factor?

Methods already in the repo:

- County Tier 1: `data/us_county_2006_vs_2019_AN_v2.csv.gz`, documented in `docs/US_COUNTY_RUN_AN_v2.md`.
- State EPA comparison: `data/us_state_epa_consistency_national_AN_v4.csv` and `data/us_state_soil_n2o_breakdown_AN_v4.csv`.
- FR_Topo v1, v2, and v3: `docs/FR_TOPO_US_AN_v2.md`, `docs/FR_TOPO_US_AN_v3.md`, `docs/FR_TOPO_US_AN_v4.md`.
- Arid diagnosis: `docs/ARID_SOIL_N2O_DIAGNOSIS_AN_v1.md`.
- NC, DE, MD driver check: `docs/NC_DE_MD_SOIL_DRIVER_AN_v1.md`.

Results to use, with file traces:

| Result | Value | File |
|---|---|---|
| National soil N2O / EPA, IPCC 2019, before FR_Topo | 0.2833 | `data/us_state_epa_consistency_national_AN_v4.csv` |
| National soil N2O / EPA after v1 | 0.5461 | `data/us_state_soil_n2o_frtopo_national_AN_v5.csv` |
| National soil N2O / EPA after v2 | 0.4666 | same file |
| National soil N2O / EPA after v3 | 0.4395 | same file |
| EPA 50-state cropland soil N2O, direct plus indirect | 202.593547 Tg | sum of `data/us_state_soil_n2o_breakdown_AN_v4.csv`, `D_allocated`, excluding DC |
| EPA 50-state grassland soil N2O, direct plus indirect | 88.206824 Tg | same sum |
| EPA 50-state soil N2O | 290.800364 Tg | same sum |
| ghgsim soil before FR_Topo / EPA cropland soil | 0.4067 | 82.385144 / 202.593547; not a cropland ratio |
| ghgsim soil after v3 / EPA cropland soil | 0.6308 | 127.799533 / 202.593547; not a cropland ratio |
| NC / DE / MD soil ratio before FR_Topo | 0.8191 / 0.9704 / 0.7305 | `data/us_nc_de_md_soil_driver_AN_v1.csv` |
| NC / DE / MD soil ratio after v3 | 1.7563 / 1.6533 / 1.2351 | same file |
| ghgsim national PRP N | 4095.863 kt | `data/us_national_soil_n_inputs_AN_v1.csv` |
| EPA 2020 PRP N | 4003 kt | same file, Table A-176 |
| ghgsim grass residue and SOM plus asymbiotic fixation | 0 | same file |

Figures, not yet drawn:

1. State soil N2O / EPA for before FR_Topo, v1, v2, and v3. Data: `data/us_state_soil_n2o_frtopo_AN_v5.csv`.
2. EPA cropland versus grassland soil N2O by state, beside ghgsim soil N2O. Data: `data/us_state_soil_n2o_breakdown_AN_v4.csv`.
3. National nitrogen inputs, ghgsim recovered N versus EPA Table A-176 year 2020. Data: `data/us_national_soil_n_inputs_AN_v1.csv`.
4. Arid-state component bars: EPA grassland direct, EPA cropland direct, ghgsim synthetic N, manure, PRP, and residue. Data: `data/us_arid_soil_n2o_diagnosis_AN_v1.csv`.
5. NC, DE, and MD ratios before and after each FR_Topo version. Data: `data/us_nc_de_md_soil_driver_AN_v1.csv`.

## (c) Open gaps and data needed

- EPA state nitrogen inputs for synthetic fertilizer, manure, residue, PRP, grass residue, and mineralization. The state workbook and the annex pages opened here do not provide them.
- A cropland/grassland label on the ghgsim county results, or a separate grassland residue and PRP accounting, before a cropland gap or grassland gap can be measured.
- IPCC 2019 FracRenew for US hay and pasture, and a land-use soil-carbon loss series for F_SOM.
- Census overlap of tile and ditch acres. The current rule uses the larger value because the overlap is unpublished.
- Withheld county drainage: 441 counties had withheld 2022 tile acres in the v2 check and were left at the v1 fraction. They were not imputed. Source: `docs/FR_TOPO_US_AN_v3.md`.
- Measurement data. The EPA comparison is a consistency check. It does not show which inventory is closer to flux measurements.
- 2022 EPA component and nitrogen-input tables. Table A-176 and Tables A-180 and A-181 publish components through 2020 and describe 2021-2023 as data splicing.
