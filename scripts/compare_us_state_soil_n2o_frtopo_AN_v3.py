"""Apply the Liang dry-region EF where a computed FR_Topo_US exists.

Consistency check, not validation. Direct soil N2O from synthetic N, applied
manure N, and non-rice crop residue is rescaled from the IPCC 2019 EF1 used
in the county run to the Liang dry-region EF. Pasture N, rice, and indirect
soil N2O are left unchanged. The Holos winter correction and RF factors are
not applied.

Liang dry EF, opened text: EF_Topo = EF_CT(PE) * FR_Topo + EF_CT(P) * (1 - FR_Topo),
with EF_CT = exp(0.00558 * moisture_mm - 7.7).

A county is adjusted only when FR_Topo_US was computed and May-October
Hargreaves P/PE is below 1. Other counties keep the IPCC 2019 county result.

Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v2.csv"
PPE = ROOT / "data" / "county_p_pe_may_oct_AN_v2.csv"
OUT = ROOT / "data" / "us_state_soil_n2o_frtopo_AN_v3.csv"
OUT_NAT = ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v3.csv"
OUT_BEFORE = ROOT / "data" / "us_state_soil_n2o_frtopo_before_after_AN_v3.csv"
STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY"
).split()
ADJUST = {"synthetic_N", "manure_N_applied"}


def ef_ct(moisture_mm: float) -> float:
    return math.exp(0.00558 * moisture_mm - 7.7)


def liang_dry_ef(precip_mm: float, pe_mm: float, fr_topo: float) -> float:
    return ef_ct(pe_mm) * fr_topo + ef_ct(precip_mm) * (1.0 - fr_topo)


def old_ef1(category: str, zone: str) -> float | None:
    wet = not zone.endswith("_dry")
    if category == "synthetic_N":
        return 0.016 if wet else 0.005
    if category == "manure_N_applied" or (
        category.startswith("crop_residue:") and category != "crop_residue:rice"
    ):
        return 0.006 if wet else 0.005
    return None


def ratio(numer: float | None, denom: float | None) -> str:
    if numer is None or denom is None or denom == 0.0:
        return ""
    return f"{numer / denom:.4f}"


def fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epa", default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx")
    args = parser.parse_args()
    for path in (OUT, OUT_NAT, OUT_BEFORE):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    fr = {}
    with FRTOPO.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["fr_topo_status"] == "computed" and row["fr_topo_us"] != "":
                fr[row["fips"]] = float(row["fr_topo_us"])
    climate = {}
    with PPE.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            climate[row["fips"]] = (
                float(row["growing_season_precip_mm"]),
                float(row["growing_season_pe_mm"]),
                float(row["p_over_pe_hargreaves"]),
            )

    before = defaultdict(float)
    after = defaultdict(float)
    before_direct = defaultdict(float)
    after_direct = defaultdict(float)
    indirect = defaultdict(float)
    adjusted_counties = set()
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            source = row["source"]
            if not source.startswith("soil_n2o"):
                continue
            key = (row["variant"], row["state"])
            amount = float(row["t_co2e_2019"]) / 1_000_000.0
            before[key] += amount
            new_amount = amount
            if source == "soil_n2o_direct":
                before_direct[key] += amount
                category = row["category"]
                fips = row["fips"]
                ef_old = old_ef1(category, row["zone_primary"])
                clim = climate.get(fips)
                if (
                    ef_old
                    and fips in fr
                    and clim is not None
                    and clim[2] < 1.0
                    and clim[1] > 0.0
                ):
                    ef_new = liang_dry_ef(clim[0], clim[1], fr[fips])
                    new_amount = amount * (ef_new / ef_old)
                    adjusted_counties.add(fips)
                after_direct[key] += new_amount
            elif source in ("soil_n2o_indirect_vol", "soil_n2o_indirect_leach"):
                indirect[key] += amount
            after[key] += new_amount

    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "compare_us_state_epa_AN_v2",
        ROOT / "scripts" / "compare_us_state_epa_AN_v2.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    epa = module.load_epa(Path(args.epa))

    note = (
        "consistency check, not validation; Liang dry EF applied for "
        f"{len(adjusted_counties)} counties with computed FR_Topo_US; "
        "indirect soil N2O unchanged"
    )
    variants = ("D_allocated", "disclosed", "reconstructed")
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "state",
                "before_soil_MMT",
                "after_soil_MMT",
                "epa_2022_soil_Tg",
                "before_over_epa",
                "after_over_epa",
                "note",
            ]
        )
        for variant in variants:
            for state in STATES:
                epa_value = epa.get((state, "soil_N2O"))
                b = before.get((variant, state))
                a = after.get((variant, state))
                writer.writerow(
                    [variant, state, fmt(b), fmt(a), fmt(epa_value), ratio(b, epa_value), ratio(a, epa_value), note]
                )

    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "before_MMT",
                "after_MMT",
                "epa_2022_Tg",
                "before_over_epa",
                "after_over_epa",
                "n_states",
                "adjusted_counties",
                "note",
            ]
        )
        pieces = (
            ("soil_N2O", before, after, "soil_N2O"),
            ("soil_direct", before_direct, after_direct, "soil_direct"),
            ("soil_indirect", indirect, indirect, "soil_indirect"),
        )
        for variant in variants:
            for piece, before_map, after_map, epa_key in pieces:
                b = a = official = 0.0
                n = 0
                for state in STATES:
                    bv = before_map.get((variant, state))
                    av = after_map.get((variant, state))
                    epa_value = epa.get((state, epa_key))
                    if bv is None or av is None or epa_value is None:
                        continue
                    b += bv
                    a += av
                    official += epa_value
                    n += 1
                writer.writerow(
                    [
                        f"{variant}:{piece}",
                        fmt(b),
                        fmt(a),
                        fmt(official),
                        ratio(b, official),
                        ratio(a, official),
                        n,
                        len(adjusted_counties),
                        note,
                    ]
                )

    with OUT_BEFORE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["item", "before", "after"])
        writer.writerow(["adjusted_counties", "0", str(len(adjusted_counties))])
        writer.writerow(["computed_fr_topo_counties", "0", str(len(fr))])
    print(f"wrote soil comparison; adjusted counties {len(adjusted_counties)}; computed {len(fr)}")


if __name__ == "__main__":
    main()
