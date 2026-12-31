# Accounting plan: United States and Canada (AN_v2)

This plan says which ghgsim paths can carry a national greenhouse-gas
account for each country, which inputs are still missing, and what a first
national run would produce. It adds the validation stage and the equation
lineage. `docs/ACCOUNTING_PLAN_US_CA_AN_v1.md` is unchanged. No national
run was started. No number below is a new ghgsim result. Inventory figures
quoted here are the published official values, not a ghgsim recalculation.

## Canada

**Holos / IPCC Tier 2.** The Route A modules (`HolosEnteric`,
`HolosManureCH4`, `HolosManureN2O`, `HolosSoilN2O`) plus the Canada
parameter file `data/holos_params_canada_AN_v10.csv` are the Holos Canada
path. Section 4.2 (`manure_nitrogen.py`) is the printed Holos Tier 2
nitrogen method for cattle, sheep, swine, and chickens. Liquid-tank
methane and storage carbon are Phase C and Phase D. The Vermont/Delaware
four-way comparison (`docs/HOLOS_ROUTE_A_AN_v2.md`) applied Canada Ym, B0,
and MCF to US county activity. That hybrid is not a Canadian farm survey.

**National inventory method.** Canada reports enteric CH4 and manure
emissions as Tier 1 and Tier 2 (`docs/INVENTORIES_AN_v1.md`). The 2026 CRT
extract is already in the repo as a comparison target, inventory year
2024, kt CO2e on AR5: agriculture 56,403.5, enteric 26,390.3, manure
CH4+N2O 8,185.6 (`docs/INVENTORIES_AN_v1.md`). Those figures are the
published CRT totals, not a ghgsim recalculation. A ghgsim Canada
run would be compared with them. It would not replace them.

**Missing before a Canada national run**

- No Canadian livestock or crop activity file is in this checkout. There
  is no provincial census table to drive populations, diets, or manure
  systems.
- ECCC 2022 NIR, the year Holos cites for dairy Ym 5.6%, was not opened.
  ECCC 2024 and 2025 give a provincial dairy-cow range of 5.5–5.7%. The
  5.6% point in the Canada parameter file stays UNVERIFIED.
- Canada parameter rows still UNVERIFIED in `holos_params_canada_AN_v10.csv`:
  dairy Ym 5.6%, dairy-calf N rate 0.078 (two keys), dairy-calf VS
  coefficient 0.0093, and solid-cover reduction 0.25.
- Section 4.2 still needs inputs that were not opened: Table 30 bedding,
  Table 36 direct N2O factors, Table 39 swine crude protein, Table 41
  poultry intake, and Table 42 excretion rates for turkeys and other
  livestock. Diet GEI, DMI, milk, and weights are the same kind of input.
- Section 4.3 indirect manure N2O is not implemented.
- Liquid-tank methane needs daily temperature. That series is not in the
  repo for a Canadian national set.
- Holos soil N2O with `holos_liang2020` needs growing-season P and PE.
  The county P/PE file is US nClimDiv, and the note on that file says
  Hargreaves PE is not the CanSIS PE Holos uses for Canada. Canadian P,
  PE, and `FR_Topo` are not in the repo.

**What a first Canada run would produce.** Once activity and the inputs
above are in hand, one national table: enteric CH4, manure CH4, manure
N2O, and soil N2O, under Holos Canada defaults and under the IPCC path,
with the three Section 4.2 forks reported beside the print defaults. The
table would be compared with the CRT totals already extracted. Until
those inputs exist, the run is not started, and no Canada total is
estimated here.

## United States

**IPCC.** The county Tier 1 run is already done:
`docs/US_COUNTY_RUN_AN_v2.md`, IPCC 2006 and 2019, 2022 Census activity.
That run is a consistency check against EPA, not a Holos run. Its own
gaps remain: organic soils and SOM mineralisation are not estimated, and
several residue series are excluded.

**Holos US.** `data/holos_params_us_AN_v2.csv` is the Holos US parameter
file. Five rows are SOURCE-TRACED rather than independently matched:
dairy N rate 0.47 for VT and DE, beef B0 0.17 for VT and DE, and pasture
MCF 0.02. The four-way comparison used Holos US modules on 17 Vermont and
Delaware counties. A national Holos US run has not been done.

**Missing before a US Holos national run**

- `FR_Topo` for dry counties. May–October P and PE cover 3,142 counties
  (`data/county_p_pe_may_oct_AN_v2.csv`). Most counties have P/PE below 1
  under Hargreaves, and `FR_Topo` is unavailable, so a national Liang
  soil-N2O total is not reported. The IPCC EF1 path does not need
  `FR_Topo`.
- Daily temperature for the liquid-tank comparison counties is not in the
  repo. A national liquid-tank run needs the same daily series for every
  county that has a liquid system.
- Section 4.2 Tier 2 nitrogen needs county or state GEI, crude protein,
  milk, weights, bedding, and `EF_direct`. The Census county run uses
  Tier 1 N rates. Those Tier 2 inputs are not in the county files.
- The five SOURCE-TRACED Holos US rows above.
- Section 4.3 indirect manure N2O is not implemented.
- Issue 69 records that the pinned nClimDiv version and two upstream
  sources moved. A new climate pull would be a new versioned file, not a
  rebuild of the existing P/PE table.

**What a first US run would produce.** The IPCC Tier 1 national totals
already exist in the county-run document. A first Holos US national run
would produce county and national enteric CH4, manure CH4, and manure N2O
under Holos US parameters, with soil N2O on the IPCC EF1 path where
`FR_Topo` is missing. Liang soil N2O would be reported only for counties
that are not dry, or after `FR_Topo` is sourced. That run is not started
here.

## Validation

Validation is a required stage after a provincial or state budget exists.
The check is the same kind of comparison already used for the US county
run: same geography, same year, same category, same GWP, and the ratio of
the ghgsim total to the official total. The county-run document labels
that comparison a consistency check, not validation
(`docs/US_COUNTY_RUN_AN_v2.md`). This plan keeps that label. Agreement
does not prove either estimate. Disagreement can come from scope.

### Ontario check already in the repo

The Ontario greenhouse-gas budget check against a government estimate was
searched for in this checkout, in the GitHub code search for this
repository, and in the user store. No script, result file, or agreement
number for that check was found. The Ontario files that do exist are
APSIM county soils, weather, and sowing-year findings
(`docs/FINDINGS_AN_v3.md` onward, `results/ontario_shift_AN_v1/`).
`scripts/compare_ontario_AN_v3.py` compares APSIM fertiliser-induced
emission factors with a Holos-style base factor. Its own header calls
that a consistency check, not validation. `docs/FINDINGS_AN_v8.md` says
those Ontario per-hectare runs have no county nitrogen inputs. No Ontario
agreement number is cited here, because none was found.

The method that does exist, and that the provincial and state checks
reuse, is the US county EPA comparison.

### Method to reuse

From `docs/US_COUNTY_RUN_AN_v2.md` and
`data/us_national_2006_vs_2019_vs_epa_AN_v2.csv`:

- Units: CO2e. The county run reports MMT CO2e. Canada inventory tables
  use kt CO2 eq. Convert only by the unit identity 1 Tg = 1 MMT = 1,000 kt.
- GWP: AR5, CH4 28 and N2O 265. The 2026 NIR Table 1–1 and the EPA state
  workbook both use those values.
- Categories in the existing national check: Enteric CH4, Manure CH4,
  Manure N2O, Soil N2O, and the in-scope total. The county script folds
  manure direct N2O and manure indirect volatilisation and leaching into
  Manure N2O, and soil direct and indirect N2O into Soil N2O
  (`scripts/run_us_county_2006_vs_2019_AN_v2.py`).
- Metric already reported: ghgsim divided by the official total, by
  category, for the same year. The headline US variant is `D_allocated`.
- The existing method states no numeric pass/fail tolerance. None is
  added here. A tolerance is an author decision. Until that decision, the
  report is the official value, the ghgsim value, the difference, and the
  ratio.

Existing national ratios, already published, D_allocated, 2019 edition
over EPA 2022 (`docs/US_COUNTY_RUN_AN_v2.md`): enteric CH4 0.95, manure
CH4 0.92, manure N2O 0.98, soil N2O 0.28, total 0.60. Those are national
ratios against EPA Table 5-1. They are not provincial or state ratios.
No provincial or state ratio exists in this checkout.

The Canada CRT extract is a national comparison target. It is not a
provincial check, and no ghgsim/CRT ratio has been computed.

### Canada: public files

The 2026 NIR PDF no longer prints Annex 11. Table 1–2 of
*National Inventory Report 1990–2024* (ECCC, submitted April 2026;
`https://unfccc.int/sites/default/files/resource/NIR%20EN%202026.pdf`)
places agriculture data by subcategory, gas, and activity at the province
level in open.canada.ca folder F. Dataset:
`https://open.canada.ca/data/en/dataset/779c7bcf-4982-47eb-af1b-a33618a05e5b`.
The workbooks below were opened from that folder.

**Primary comparison file.** `NIR Provincial Summary Tables - Agriculture.zip`,
folder F-Agriculture (EN). One workbook per year, `1990 Agriculture.xlsx`
through `2024 Agriculture.xlsx`. Each workbook has sheets NL, PE, NS, NB,
QC, ON, MB, SK, AB, BC, and Canada SUMMARY. Units on the opened 2024
sheets are kt of each gas (CO2, CH4, N2O), not CO2e. Convert with AR5
before taking a ratio. Categories on the Ontario 2024 sheet:

- 3.A Enteric Fermentation, CH4, with livestock rows
- 3.B Manure Management, CH4
- 3.B.(b) Manure Management Systems, direct N2O and indirect N2O
- 4.D Agricultural Soils, direct and indirect N2O
- 4.F Field Burning of Agricultural Residues, CH4 and N2O
- 3.G Liming, urea, and other carbon-containing fertilizers, CO2

This is the file that splits manure CH4 from manure N2O, and direct soil
N2O from indirect soil N2O.

**Rounded provincial Table 5-1.** `NIR2026_Table_5-1_AllYears_PTs.xlsx`.
Sheets for BC, AB, SK, MB, ON, QC, NB, NS, PE, NL, and NATIONAL. Years
1990 through 2024. Units kt CO2 eq. Categories: Agriculture TOTAL,
Enteric Fermentation (CH4) with dairy, beef, and others, Manure
Management, Agricultural Soils (N2O) with direct and indirect sources,
Crop Residue Burning (CH4 and N2O), and Lime and Urea Application (CO2).
Manure CH4 and manure N2O are combined. The sheet note says totals may
not add up due to rounding. Use this table as a rounded cross-check, not
as the category split.

**Indirect soil detail.** `NIR2026_Ag_Indirect_SoilN2O_Summary.xlsx`,
sheet Data, source line "NIR 2026". Years 1990–2024. Provinces AB, BC,
MB, NB, NL, NS, ON, PE, QC, SK. Columns include N applied, N leached,
emissions leached (Mt CO2e), N volatilized, and emissions volatilized
(Mt CO2e).

**Sector context, not the agriculture split.** Folder A,
`EN-GHG_IPCC_ON.xlsx` and the matching files for the other provinces and
for YT, NT, and NU. Ontario summary title: "1990-2024 GHG Emissions by
IPCC Sector for Ontario". Units kt CO2 eq. Agriculture rows: Enteric
Fermentation, Manure Management, Agricultural Soils with Direct Sources
and Indirect Sources, Field Burning of Agricultural Residues, and Liming,
Urea Application and Other Carbon-Containing Fertilizers.

**Last NIR edition whose PDF still prints Annex 11.** ECCC 2025 NIR
Part 3, `https://unfccc.int/sites/default/files/resource/2025NIR%20-%20Part%203.pdf`,
inventory years through 2023. Annex 11, Tables A11–2 through A11–28.
Ontario selected years: Table A11–12. Ontario 2023 by gas: Table A11–13.
Units kt CO2 eq. Table A11–13 states GWP 28 for CH4 and 265 for N2O.
Agriculture rows match the folder A list above. Manure Management on
Table A11–13 is split by gas. The annex note says provincial estimates
may not sum to the national total because of rounding. Use the 2026
folder F workbooks for the current edition. Use Annex 11 only when the
comparison year is 2023 or earlier and the PDF table is the cited source.

### Canada: category mapping

| ghgsim output | NIR folder F, 2024 agriculture workbook | Table 5-1 PTs |
|---|---|---|
| Enteric CH4 | 3.A Enteric Fermentation, CH4 | Enteric Fermentation (CH4) |
| Manure CH4 | 3.B Manure Management, CH4 | inside Manure Management |
| Manure N2O, direct | 3.B.(b) direct N2O | inside Manure Management |
| Manure N2O, indirect | 3.B.(b) indirect N2O | inside Manure Management |
| Soil N2O, direct | 4.D direct soil emissions | Direct Sources |
| Soil N2O, indirect | 4.D indirect soil emissions | Indirect Sources |
| Lime and urea CO2 | 3.G | Lime and Urea Application (CO2) |
| Residue burning | 4.F | Crop Residue Burning |

Pasture, range, and paddock N2O is a soil row in the NIR workbook. The
county-run mapping keeps pasture N2O with soils. Keep that split.

ghgsim covers enteric, manure CH4, manure N2O, soil N2O, lime and urea
CO2, and crop-residue nitrogen. Residue burning is outside the county
run (`docs/US_COUNTY_RUN_AN_v2.md`: no residue burning). Section 4.3
indirect manure N2O is not implemented, so a Holos Section 4.2 run cannot
yet fill the NIR indirect manure N2O row. The IPCC manure modules do
compute indirect volatilisation; IPCC 2006 `HolosManureN2O` omits
leaching because IPCC 2006 gives no default FracLeachMS.

### Canada: provinces and territories that lack inputs

Every province lacks the livestock and crop activity file a ghgsim
budget needs. That is NL, PE, NS, NB, QC, ON, MB, SK, AB, and BC.

Yukon, Northwest Territories, and Nunavut are absent from Table 5-1 PTs,
from the 2024 agriculture workbook, and from the indirect soil workbook.
In the opened folder A summaries, the agriculture row is "-". The 2025
Annex 11 agriculture row for those territories is also "-". There is no
official provincial agriculture total in those files to compare, and
there is no ghgsim activity file.

Ontario has APSIM soils and weather. Those files are not a livestock or
fertiliser activity budget, and the per-hectare Ontario runs have no
county nitrogen inputs.

### United States: public files

**Comparison target.** EPA state GHG inventory workbook
`AllStateGHGData90-22_v082924.xlsx`, inside
`https://www.epa.gov/system/files/other-files/2024-09/allstateghgdata90-22_v082924.zip`.
Landing page:
`https://www.epa.gov/ghgemissions/state-ghg-emissions-and-removals`.
The README in that zip, `AllStateGHGDataPY2024_README_04212025.docx`,
says the workbook consolidates state-level data consistent with
*Inventory of U.S. Greenhouse Gas Emissions and Sinks by State: 1990-2022*
(EPA-430-R-24-006). Sheet used: `Data by UNFCCC-IPCC Sectors`. Years
Y1990 through Y2022. Units: Tg CO2e, AR5, CH4 GWP 28 and N2O GWP 265.
The README says 1 Tg = 1 million metric tons, so these units match the
county-run MMT CO2e. `geo_ref` includes the 50 states, DC, National, and
AS, GU, MP, PR, VI, UM. National agriculture rows in this workbook are
zero; the state rows carry the estimates.

Agriculture subsectors in the opened sheet:

- Enteric Fermentation, CH4, by animal
- Manure Management, CH4 and N2O separately, by animal
- Direct and indirect N2O emissions from agricultural soils, split
  Cropland and Grassland, and Direct and Indirect
- Rice Cultivation, CH4
- Field Burning of Agricultural Residues, CH4 and N2O
- CO2 from Liming, Urea Application and Other Carbon-Containing
  Fertilizers, with Liming and Urea Fertilization

The existing county comparison used EPA's national inventory, 2025
edition, Table 5-1, 2022 column, not this state workbook. The state
stage uses the state workbook, for year 2022, so it matches the county
run's activity year.

**State Inventory Tool.** EPA also publishes the State Inventory Tool.
Download page:
`https://www.epa.gov/statelocalenergy/download-state-inventory-and-projection-tool`.
The agriculture module was not downloaded or opened for this plan. Its
units and category columns are not cited from the tool. The opened state
workbook is the comparison target, because it is EPA's state inventory
consistent with the national inventory. The county-run document records
that EPA agricultural-soil estimates use DayCent. ghgsim does not
implement DayCent.

### United States: category mapping

| ghgsim output | EPA state workbook |
|---|---|
| Enteric CH4 | subsector Enteric Fermentation, CH4, sum of animal rows |
| Manure CH4 | subsector Manure Management, CH4 |
| Manure N2O | subsector Manure Management, N2O |
| Soil N2O, direct | Agricultural soils, Cropland Direct plus Grassland Direct |
| Soil N2O, indirect | Agricultural soils, Cropland Indirect plus Grassland Indirect |
| Rice CH4 | Rice Cultivation |
| Lime and urea CO2 | Liming plus Urea Fertilization |
| Residue burning | Field Burning of Agricultural Residues |

The county script's Manure N2O total includes manure indirect N2O. The
state workbook's Manure Management N2O rows are the state form of that
EPA category. Report direct and indirect soil N2O separately, and also
the soil sum, because the existing national table reports one Soil N2O
ratio.

Rice is inside the county run. Lime and urea modules exist
(`ipcc2006.lime_urea`, `holos.lime_urea_co2`) and were not part of the
county-run EPA categories. Field burning was not estimated in that run.
Report those rows as not estimated when the ghgsim side has no total.

### United States: states that lack inputs

The county result file `data/us_county_2006_vs_2019_AN_v2.csv.gz` contains
the 50 states. It does not contain DC. DC and the territories AS, GU, MP,
PR, VI, and UM are in the EPA workbook and outside that county run. They
lack the county activity the existing run used.

For the IPCC Tier 1 path, the 50 states have the 2022 Census activity
already used in the county run. Summing that existing county file by
state is the state budget for that path. That sum has not been compared
with the state workbook. No state ratio is reported here.

For a Holos US national run, every state still lacks the Tier 2 diet,
manure-system, and Section 4.2 inputs listed above, except the 17 Vermont
and Delaware counties already used in the four-way comparison. `FR_Topo`
is missing for dry counties. Daily temperature for liquid tanks is not in
the repo. The county soil run omits organic soils, SOM mineralisation,
and several residue series, so a soil ratio against EPA will reflect that
scope gap. The published national soil ratio is 0.28 for the 2019
D_allocated run.

### What the validation stage produces

After the missing activity exists, one table per province and one table
per state: official value, ghgsim value, difference, and ghgsim/official
ratio, by the categories above, for one stated year and one stated
edition. Canada uses inventory year 2024 and the folder F workbooks,
unless a later edition is opened and cited. The United States uses year
2022 and the state workbook above, unless a later state file is opened
and cited. No such table is produced in this plan.

## Lineage

ghgsim implements published equations. Holos file:line notes are
traceability. They are not copied source. "Holos US" in this repo is the
same Holos modules with `data/holos_params_us_AN_v2.csv`, not a separate
codebase. Canada's NIR method is the comparison target. No module cites
OpenNIR-Ag, and that name does not appear in this checkout.

| Module | Equation source | Tier | Country-specific factors used | Named forks |
|---|---|---|---|---|
| `ipcc2006.enteric` | IPCC 2006 Vol 4 Ch 10 Eq 10.21 | Tier 2 | IPCC defaults in `data/ipcc_params_AN_v10.csv` | none in the Holos registry |
| `ipcc2019.enteric` | IPCC 2019 Refinement Eq 10.21, diet-specific Ym | Tier 2 | 2019 Ym tables | none in the Holos registry |
| `ipcc2006.manure` | IPCC 2006 Eq 10.23, 10.25–10.29 | Tier 1 | IPCC defaults; FracLeachMS omitted unless supplied | none in the Holos registry |
| `ipcc2019.manure` | IPCC 2019 Eq 10.23, 10.25–10.29, 10.34 | Tier 1–2 factors | 2019 Table 10.17 MCF | none in the Holos registry |
| `ipcc2006.soil_n2o` | IPCC 2006 Eq 11.1, 11.9, 11.10 | Tier 1 | IPCC EF1 0.01 | none in the Holos registry |
| `ipcc2019.soil_n2o` | IPCC 2019 climate-disaggregated EF1, EF4, FracLEACH | Tier 1–2 | 2019 climate factors | none in the Holos registry |
| `ipcc2006.lime_urea` | IPCC 2006 Eq 11.12, 11.13 | Tier 1 | IPCC factors | none |
| `ipcc2019.crop_residue` | IPCC 2019 Eq 11.6, 11.7 | Tier 1 | Table 11.1a | none |
| `holos.enteric` | IPCC 2006 Eq 10.21 and Eq 10.3 by default | Tier 2 | Canada file, or US file on the Holos US path | `HOLOS.GE.digestibility`, `HOLOS.ENTERIC.calf_zero`, `HOLOS.YM.dairy` |
| `holos.vs` | IPCC 2006 Eq 10.24 by default | Tier 2 | same parameter files | `HOLOS.VS.digestibility`, `HOLOS.VS.urinary_energy`, `HOLOS.VS.calf_coeff` |
| `holos.manure_ch4` | IPCC 2006 Eq 10.23 by default | Tier 1–2 | same; liquid-tank option is Holos V4 | `HOLOS.CH4.cover_reduction`, `HOLOS.CH4.turkey_zero`, `HOLOS.CH4.liquid_tank` |
| `holos.manure_n2o` | IPCC 2006 Eq 10.25–10.27 and 10.30 by default | Tier 1 | dairy-calf N rate 0.078 is UNVERIFIED | `HOLOS.NEX.calf_nrate` |
| `holos.manure_nitrogen` | Holos V4 Section 4.2, Pogue et al. 2026 print, PDF commit `913bc8c` | Tier 2 | diet, bedding, and EF inputs; tables not opened stay inputs | `HOLOS.NEX.swine_prgain_weight`, `HOLOS.NEX.preweaned_bedding`, `HOLOS.NEX.dairy_calf_bedding` |
| `holos.liquid_tank` | Holos V4 Eq 4.1.3-1 through 4.1.3-10, same print | Tier 2 | daily temperature, not in the repo for a national set | `HOLOS.STORAGE.year_reset`, `HOLOS.STORAGE.temp_window`, `HOLOS.STORAGE.cli_no_drain` |
| `holos.storage_carbon` | Holos V4 Eq 4.1.3-13 through 4.1.3-17, same print | Tier 2 | excretion and bedding carbon are inputs | `HOLOS.STORAGE.carbon_removal` |
| `holos.soil_n2o` | IPCC 2006 Eq 11.1, 11.9, 11.10 by default; optional Holos V4 Sec 2.5 / Liang et al. 2020 | Tier 1 default; Liang path is country-specific | Canada or US climate; Rochette 2008 supplies `FR_Topo` only | `HOLOS.N2O.ef1` |
| `holos.fields` | IPCC 2006 Eq 11.3–11.5 | Tier 1 | none beyond the supplied N | none |
| `holos.crop_residue` | IPCC 2019 Eq 11.6, 11.7 | Tier 1 | IPCC residue factors | none |
| `holos.lime_urea_co2` | IPCC 2006 Eq 11.12, 11.13 | Tier 1 | IPCC factors | none |
| livingghg v3 | IPCC 2006 and 2019 enteric, manure, and soil N2O | Tier 1–2 | legacy params in `legacy/livingghg_AN_v3/` | legacy forks F001 onward, separate from the Holos registry |

Holos pins used by the later phases: algorithm print Pogue et al. 2026 at
`913bc8c`; Section 4.2 C# read at `16c0fa7`; storage-carbon C# read at
`53401a022f6c`. Earlier soil notes cite the Holos docx at `036f862`.
Little et al. 2008 is cited by the soil module as Holos methodology. The
default soil equations remain IPCC 2006.

DayCent is EPA's Tier 3 soil method, named in the county-run document and
in `docs/INVENTORIES_US_AN_v1.md`. ghgsim does not implement DayCent.
Canada's NIR uses Tier 1 and Tier 2 for enteric and manure, and Tier 1
and Tier 2 for soil N2O (`docs/INVENTORIES_AN_v1.md`). That method is
what the official totals were built with. It is not the equation source
of the ghgsim modules.

**Is ghgsim rooted in IPCC, in Holos, or something else?** The default
livestock and soil equations are IPCC 2006, with IPCC 2019 Refinement
modules beside them. The Holos path keeps those IPCC defaults and adds
Holos V4 equations where the opened print is the method being
implemented: liquid-tank methane, storage carbon, Section 4.2 manure
nitrogen, and the optional Liang soil factor. livingghg v3 is the earlier
IPCC engine this repository builds on. ghgsim is not an implementation of
Canada's NIR method, of OpenNIR-Ag, or of DayCent.

## Order

1. Keep the published inventory extracts as the comparison targets.
2. Source the missing activity and the unopened tables before any national
   Holos total.
3. Run Canada and the United States separately. Do not fill a missing
   input with a value from the other country.
4. After a provincial or state budget exists, run the validation stage
   above. Report the ratio. Do not apply a tolerance until one is chosen.
