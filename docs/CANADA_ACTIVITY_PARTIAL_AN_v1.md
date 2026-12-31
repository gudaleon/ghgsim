# Canada activity and FR_Topo: documented partial (AN_v1)

Canada was deprioritized after this work had started. The provincial activity
files were not built. No StatCan value was written into `data/`.

## What exists

- `scripts/build_canada_activity_AN_v1.py` reads public Statistics Canada CSV zips
  and leaves a blank VALUE blank. It was not run.
- `scripts/build_frtopo_AN_v1.py` copies Holos ecodistrict Ftopo and computes
  Canadian provincial Pwet from Soil Landscapes of Canada v3.2. It was not run.
  Pwet is not FR_Topo. Rochette et al. 2008 defines Ftopo = Pwet x Pcult.

## What was opened and not committed

Downloads stayed in `/tmp/ghgsim_src` and are not repository files:

- StatCan table zips, including cattle and crop tables. Hog table 32-10-0160-01
  starts in 2008. The CSV zip for inactive table 32-10-0145-01 returned an empty body.
- SLC v3.2 national zip from
  `https://sis.agr.gc.ca/nsdb/ca/cac003/cac003.20110308.v3.2/ca_all_slc_v3r2.zip`.
  Citation: Soil Landscapes of Canada Working Group, 2011, SLC v3.2, AAFC.
- Holos `ecodistrict_to_ecozone_mapping.csv` at commit
  `16c0fa7146b39ef1ff0d063c8049b13ae28b1093`. Column Ftopo is a percent.

## Stop point

No provincial livestock CSV, no provincial crop CSV, and no Canadian FR_Topo CSV
were written. Ontario budgets were not used. The US work continued from this point.
