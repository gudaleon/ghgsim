# US Holos / Tier 2 inputs (AN_v1)

What a later US Holos or Tier 2 run still needs, and what was written from opened sources.
No national Holos run was made. No number below was filled from a guess.

## FR_Topo for dry counties

File: `data/us_dry_county_frtopo_gap_AN_v1.csv`. Script: `scripts/build_us_frtopo_gap_AN_v1.py`.

Dry means May-October P/PE < 1 under Hargreaves in `data/county_p_pe_may_oct_AN_v2.csv`.
That file has 3,142 counties: 3,041 dry and 101 wet.

`fr_topo` is blank on every dry county. Rochette et al. 2008, Can. J. Soil Sci. 88:641-654,
doi:10.4141/cjss07025, defines Ftopo = Pwet x Pcult from Canadian landform classes.
Liang et al. 2020, doi:10.1007/s10705-020-10058-w, uses that factor. Neither paper publishes
a US county FR_Topo. No DEM calculation was made.

Holos dry equation, algorithm document Eq 2.5.2:
`ef_topo = ef_pe * fr_topo + ef_p * (1.0 - fr_topo)`.
Without FR_Topo, that dry equation cannot be run for the 3,041 dry counties.

## Daily temperature for liquid-manure systems

File: `data/us_county_daymet_daily_tmean_2022_AN_v1.csv.gz`.
Gaps: `data/us_county_daymet_daily_tmean_2022_gaps_AN_v1.csv`.
Script: `scripts/build_us_daymet_daily_temp_AN_v1.py`.

Source: Daymet single-pixel API, `https://daymet.ornl.gov/single-pixel/api/data`,
year 2022, variables tmax and tmin. Each response cites:
Thornton, M.M., R. Shrestha, Y. Wei, P.E. Thornton, S-C. Kao, and B.E. Wilson. 2022.
Daymet: Daily Surface Weather Data on a 1-km Grid for North America, Version 4 R1.
ORNL DAAC, Oak Ridge, Tennessee, USA. https://doi.org/10.3334/ORNLDAAC/2129.
Software version in the response: Daymet Software Version 4.0.

Points are `lat_intpt` and `lon_intpt` from `data/county_climate_zones_AN_v1.csv`.
Daily mean is `(tmax + tmin) / 2`, the same definition as
`docs/COUNTY_CLIMATE_ANNUAL_AN_v1.md`.

3,137 counties have 365 days (1,145,005 rows). Five internal points returned
Daymet HTTP 400, message `Daymet Tile was not found`:
Aleutians West (02016), San Francisco County (06075), Plaquemines Parish (22075),
Knox County ME (23013), Aransas County (48007). Those points were not moved.

nClimDiv already in the county climate build is monthly and annual, not daily.
The liquid tank in `src/ghgsim/modules/holos/liquid_tank.py` needs a daily series.
This file is that input. The tank was not run.

gridMET and PRISM were not downloaded. Daymet covered CONUS, Alaska, and Hawaii
test points before the county pull.

## Tier 2 nitrogen inputs

File: `data/us_epa_state_cattle_nex_vs_2022_AN_v1.csv`.
Script: `scripts/build_us_epa_state_nex_AN_v1.py`.

EPA Inventory of U.S. Greenhouse Gas Emissions and Sinks: 1990-2023, Annex 3 Part B,
Table A-156, pages A-354 and A-355. Fifty states. Units kg/animal/year, year 2022.
The table footnote says it was not updated for the 1990-2023 inventory.
Vermont dairy-cow Nex in this extract is 153, which matches `HOLOS.Nex.dairy|VT` in
`data/holos_params_us_AN_v2.csv`. Delaware dairy-cow Nex is 141; the param file stores 145.8
and cites Table A-177. Those two citations were not reconciled by changing either file.

Table A-154 on page A-352 lists cattle B0: dairy cows 0.24, dairy heifers and NOF cattle 0.17,
feedlot steers and heifers 0.33.

Table A-155 is national VS and Nex by year for swine, poultry, sheep, goats, horses,
mules and asses, and cattle calves, in kg/day/1000 kg animal mass. It is not a state table
and was not extracted into a new CSV.

Holos Section 4.2 needs crude protein, gross energy, milk, weights, bedding, and EF_direct.
Annex page A-342 says percent crude protein is a CEFM input. No state or county crude-protein
table was found in the opened annex pages. Those diet inputs remain gaps. EPA state Nex is
an inventory result, not a Holos diet input.

DC is not in Table A-156.

## Five previously source-traced Holos US rows

`data/holos_params_us_AN_v2.csv` is unchanged. The check is in
`data/holos_params_us_AN_v3.csv`. Stored values were left as they were.
Status on the five rows is UNVERIFIED because the stored value was not confirmed
as the cited cell.

| key | stored | opened cell |
|---|---:|---|
| HOLOS.Nrate.dairy VT and DE | 0.47 | IPCC 2006 Table 10.19 p. 10.59: North America dairy 0.44; Asia dairy 0.47. Cited Table 10A-5 is not the Nrate table. |
| HOLOS.B0.beef VT and DE | 0.17 | IPCC 2006 Table 10A-5 p. 10.78: North America other cattle Bo 0.19. Table 10A-7 is market swine. EPA 2025 Table A-154: NOF cattle and dairy heifers B0 0.17; feedlot 0.33. |
| HOLOS.MCF.pasture US | 0.02 | IPCC 2006 Table 10.17 p. 10.44: pasture 1.0% at <=10 C, 1.5% in the cool block that includes 15 C, 2.0% in the warm block. Table 10A-5: pasture 1.5% at 15 C. Stored 0.02 matches the warm cell. |

## Canada

Canada was deprioritized. See `docs/CANADA_ACTIVITY_PARTIAL_AN_v1.md`.
