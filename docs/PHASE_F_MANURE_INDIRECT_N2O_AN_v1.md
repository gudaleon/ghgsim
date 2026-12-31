# Holos Section 4.3: indirect manure N2O (AN_v1)

Printed equations from Pogue et al. 2026, Holos Version 4.0 Algorithm Documentation,
pages 173-188, PDF commit `913bc8c`. Equations were read from page images.
This is not a translation of the GPL sources. The opened C# at commit
`16c0fa7146b39ef1ff0d063c8049b13ae28b1093` was read only where noted.

Module: `src/ghgsim/modules/holos/manure_indirect_n2o.py`.
Tests: `tests/test_manure_indirect_n2o.py`.
Fork registry: `data/holos_forks_AN_v10.json`.
Trace: `data/coefficient_trace_AN_v12.csv`.

No national Holos run. Tables 36, 43, 44, and 63 were not opened as value tables.
Climate volatilization and leaching factors, housing and storage emission factors,
nitrification fractions, and dairy barn temperature stay inputs.

## Equations implemented from the print

| item | print |
|---|---|
| Eq 4.3.1-1 | Lactating dairy FracurinaryN = 3.296 x CP + 0.0084, clamped to [0, 1] |
| Eq 4.3.1-2 | Non-lactating dairy FracurinaryN = -19.26 x CP^2 + 6.62 x CP + 0.022, clamped to [0, 1] |
| Beef and sheep box, p. 175 | 0.4 if CP < 0.09; 0.57 if 0.09 <= CP < 0.15; 0.61 if CP >= 0.15 |
| Eq 4.3.1-8 and 4.3.1-12 | ATA = 1.041^T / 1.041^15. Beef barn uses outdoor T + 2 |
| Eq 4.3.2-3 to 4.3.2-5 | Beef solid storage uses T + 2. Dairy solid and poultry storage: 1 - 0.058 x (17 - T). Dairy liquid: 1 - 0.058 x (15 - T) |
| Poultry boxed defaults, p. 181 | TAN rates broilers 0.0007, layers 0.0011, turkeys 0.0026. Housing EF 0.26, 0.25, 0.25. Storage EF 0.087. Broiler footnote arithmetic is 0.18/273 = 0.00066; the boxed default is 0.0007 |
| Eq 4.3.2-2 | Immobilization default 0. Mineralization default 0.46 compost, 0.28 stockpile, 0.10 liquid dairy. Nitrification stays a Table 44 input |
| Eq 4.3.2-11 and 4.3.3-14 | Removal multiplies the volume ratio by 1000 |
| Eq 4.3.6-3 | Nitrate uses group amounts |
| Eq 4.3.8-1 | Page labels the result kg N2O while the symbols are N2O-N. No 44/28 conversion is printed, and none is applied |

## Named fork

`HOLOS.N2OIND.tan_removal`. Default `source_correct` applies the printed removal.
`holos_as_coded` leaves the TAN stock unchanged.
Opened daily accumulation: `BeefAndDairyResultsServiceBase.cs:138-140` and
`PoultryResultsService.cs:249-251` add the day's flow and do not apply Eq 4.3.2-11
or Eq 4.3.3-14.

The opened C# uses 1.041, matching the print. Poultry housing EF is not
temperature-adjusted, matching Eq 4.3.3-5.

## Hand cases

The tests use stated inputs, including emission factors that are not taken from
the unopened tables. They check the printed arithmetic, the clamp, the beef
CP steps, the temperature reference points, the storage TAN adjustment, both
removal options, and one indirect N2O hand case.
