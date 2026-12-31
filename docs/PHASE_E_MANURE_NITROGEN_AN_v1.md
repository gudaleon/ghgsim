# Phase E: manure nitrogen (AN_v1)

Direct manure nitrogen and direct manure N2O from the opened Holos V4
algorithm document, Section 4.2. This file does not overwrite
`docs/PHASE_D_STORAGE_CARBON_AN_v1.md`. No GPL source was copied.
`src/ghgsim/modules/holos/manure_n2o.py` (IPCC 2006 Eq 10.25–10.30) is
unchanged.

## What was opened

- Pogue et al. (2026) *Holos Version 4.0 Algorithm Documentation*, print PDF
  on holos-aafc/Holos at `913bc8c`, **Section 4.2**, pages 165–173
  (Eq 4.2.1-1 through Eq 4.2.1-34, and Eq 4.2.2-1 through Eq 4.2.2-2).
  Equations were read from page images. Section 4.3 starts on page 173 and
  is not implemented here.
- The nitrogen methods in the public C#, read only, at commit
  `16c0fa7146b39ef1ff0d063c8049b13ae28b1093` (2026-12-16).

## Equations that match the print

| equation | print | code |
|---|---|---|
| 4.2.1-1, 4.2.1-16 | `PI = GEI/18.45 × CP` | `CalculateProteinIntake`, `AnimalResultsServiceBase.cs:1494-1496` |
| 4.2.1-2 | `PR_fetal = 5/365` | `:1503-1505`, `CoreConstants.DaysInYear = 365` |
| 4.2.1-3 | milk × protein × calves/cows; dairy ratio is 1 | `:1517-1536`; dairy sets `animalsAreAlwaysLactating` |
| 4.2.1-4 to 4.2.1-7 | empty weight, empty gain, retained energy, protein gain | `:1555-1603`; applied when start weight ≠ end weight (`ManagementPeriod.cs:396-398`) |
| 4.2.1-8 | `PI/6.25 − (PR_fetal/6.25 + PR_lactation/6.38 + PR_gain/6.25)` | `:1615-1622` |
| 4.2.1-9 to 4.2.1-15 | beef-calf protein and N | `:2387-2467`; beef calf path `BeefCattleResultsService.cs:185-218` |
| dairy calf | default `N_excretion_rate` 0.078 | `DairyCattleResultsService.cs:194` |
| 4.2.1-17, 4.2.1-18 | sheep `PR = 0.10`; `PI×(1−PR)/6.25` | `SheepResultsService.cs:256-260`, `:574-576` |
| 4.2.1-19 | `PI = DMI × CP/100` | swine uses `CrudeProteinContent`, which is `CrudeProtein/100` (`Diet.cs:148-150`); poultry divides by 100 (`PoultryResultsService.cs:409-413`) |
| 4.2.1-20 to 4.2.1-22 | breeding-sow protein | `SwineResultsService.cs:330-364` |
| 4.2.1-23 arithmetic | `(BW_final − BW_initial) × PR_gain / days`, `PR_gain = N_gain × 6.25` | `:375-382` multiplies the lookup by 6.25. The lookup weight is a fork. |
| 4.2.1-24 | `(PI/6.25 − PR/6.25) × adjustment` | `:392-397`. The print says the adjustment is currently 1. `Diet.cs:66` starts the factor at 1. |
| 4.2.1-25 to 4.2.1-28 | chicken protein and N | `PoultryResultsService.cs:409-469` |
| 4.2.1-29 | rate × animals | `AnimalResultsServiceBase.cs:1633-1637` |
| 4.2.1-31, 4.2.1-32 | bedding rate and amount, adult groups | `:1378-1397`, `:1466-1474` |
| 4.2.2-1, 4.2.2-2 | excretion rate × EF, then × animals | `:1777-1793`. Bedding N is not in this equation. |

Printed constants used because they were read from the pages: 18.45, 5/365,
milk protein 0.0338 (beef) and 0.035 (dairy), 0.891, 0.956, 0.0635, 0.75,
1.097, 268, 29.4, 6.25, 6.38, calf retention 0.20 and 0.40, dairy calf
0.078, sheep 0.10, swine 0.025, 6.25, 350 and 0.98, layer defaults 0.175,
0.0015, 0.12 and 48.50, broiler `PR_gain` 0.175.

Table 40 is a link in the print to the C# provider. The lookup values
(0.031, 0.028, 0.025, 0.024, 0.021, and 0 below 4 kg) were read from
`Table_40_Swine_Default_PrGain_Values_Provider.cs` at `16c0fa7`.

## Inputs that were not filled

Table 30 (bedding rate, bedding N, moisture), Table 36 (`EF_direct`),
Table 39 (swine crude protein), Table 41 diet intake and crude protein,
and Table 42 (default N excretion for turkeys and other livestock) were
not opened as value tables. Those quantities are inputs. Diet GEI, DMI,
milk yield, and body weights are inputs. No county nitrogen total is
reported.

The print's dairy-calf 0.078 is the Section 4.2 default. The existing
fork `HOLOS.NEX.calf_nrate` remains the IPCC 2006 comparison used by
`manure_n2o.py`. It is not re-labelled here.

A non-positive average daily gain makes Eq 4.2.1-6 and Eq 4.2.1-7
undefined as printed (a fractional power, and a division by ADG). The
print limits those equations to growing animals. Protein retained for
gain is 0 in that case. The C# does the same (`:1577-1600`).

## Forks

**`HOLOS.NEX.swine_prgain_weight`.** Page 170 says `PR_gain` is calculated
for the final body weight of the stage. `source_correct` looks Table 40
up at the final weight. `holos_as_coded` uses the median of the start and
end weights (`SwineResultsService.cs:208-209`). Hand case: 20 kg to 40 kg
over 20 days. Final weight 40 kg returns N gain 0.024, so protein retained
is 0.15 kg/head/day. The median 30 kg returns 0.025, so the coded result
is 0.15625.

**`HOLOS.NEX.preweaned_bedding`.** Page 172 says the default bedding rate
for pre-weaned animals is zero, and a user non-zero rate is still counted.
`source_correct` applies Eq 4.2.1-31 and Eq 4.2.1-32 to the supplied rate.
`holos_as_coded` sets the amount to 0 for beef calves
(`BeefCattleResultsService.cs:226`), lambs (`SheepResultsService.cs:273-274`),
and swine piglets that are not weaned (`SwineResultsService.cs:232-234`).
Hand case: rate 2, bedding N 0.01, moisture 20%, 10 animals. Printed amount
0.16 kg N/day. Coded amount 0.

**`HOLOS.NEX.dairy_calf_bedding`.** Eq 4.2.1-32 multiplies the rate by the
number of animals. Dairy-calf code assigns the per-head rate to the group
amount (`DairyCattleResultsService.cs:201-204`). Same hand case: printed
0.16, coded 0.016.

## Not in this phase

- Section 4.3, indirect N2O, TAN, and ammonia.
- Eq 4.1.3-18.
- The Ontario maize rerun.
- A national nitrogen run.

## Tests

`tests/test_manure_nitrogen.py` checks the printed hand cases above, the
dairy-calf 0.078 default, an unfloored negative excretion rate, direct N2O
from excretion rather than bedding, and the three forks.
