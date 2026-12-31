# Accounting plan: United States and Canada (AN_v1)

This plan says which ghgsim paths can carry a national greenhouse-gas
account for each country, which inputs are still missing, and what a first
national run would produce. No national run was started. No number below
is a new result.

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

## Order

1. Keep the published inventory extracts as the comparison targets.
2. Source the missing activity and the unopened tables before any national
   Holos total.
3. Run Canada and the United States separately. Do not fill a missing
   input with a value from the other country.
