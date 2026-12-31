"""State soil N2O check for FR_Topo drainage v1, v2, and v3.

Same Liang dry-region rule as the earlier soil checks. v1 is the natural
drainage fraction, v2 subtracts 2022 tile acres, and v3 applies the Coastal
Plain max(tile, ditch) rule. Indirect soil N2O is unchanged.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import importlib.util
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v5.csv"
PPE = ROOT / "data" / "county_p_pe_may_oct_AN_v2.csv"
OUT = ROOT / "data" / "us_state_soil_n2o_frtopo_AN_v5.csv"
OUT_NAT = ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v5.csv"
OUT_SENS = ROOT / "data" / "us_soil_n2o_frtopo_sensitivity_AN_v3.csv"
STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY"
).split()
VERSIONS = {
    "v1": "fr_topo_us_v1",
    "v2": "fr_topo_us_v2",
    "v3": "fr_topo_us",
    "national_max": "fr_topo_sens_national_max",
    "coastal_ditch_only": "fr_topo_sens_coastal_ditch_only",
}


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


def load_fr(column: str) -> dict[str, float]:
    fr = {}
    with FRTOPO.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["fr_topo_status"] == "computed" and row[column] != "":
                fr[row["fips"]] = float(row[column])
    return fr


def soil_totals(fr: dict[str, float], climate: dict, county_rows: list[dict]) -> tuple[dict, dict, dict]:
    soil = defaultdict(float)
    direct = defaultdict(float)
    indirect = defaultdict(float)
    for row in county_rows:
        key = (row["variant"], row["state"])
        amount = float(row["t_co2e_2019"]) / 1_000_000.0
        if row["source"] == "soil_n2o_direct":
            ef_old = old_ef1(row["category"], row["zone_primary"])
            clim = climate.get(row["fips"])
            if ef_old and row["fips"] in fr and clim is not None and clim[2] < 1.0 and clim[1] > 0.0:
                amount = amount * (liang_dry_ef(clim[0], clim[1], fr[row["fips"]]) / ef_old)
            direct[key] += amount
        elif row["source"] in ("soil_n2o_indirect_vol", "soil_n2o_indirect_leach"):
            indirect[key] += amount
        soil[key] += amount
    return soil, direct, indirect


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epa", default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx")
    args = parser.parse_args()
    for path in (OUT, OUT_NAT, OUT_SENS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    climate = {}
    with PPE.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            climate[row["fips"]] = (
                float(row["growing_season_precip_mm"]),
                float(row["growing_season_pe_mm"]),
                float(row["p_over_pe_hargreaves"]),
            )
    county_rows = []
    before = defaultdict(float)
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if not row["source"].startswith("soil_n2o"):
                continue
            county_rows.append(row)
            before[(row["variant"], row["state"])] += float(row["t_co2e_2019"]) / 1_000_000.0

    results = {}
    for name, column in VERSIONS.items():
        results[name] = soil_totals(load_fr(column), climate, county_rows)

    spec = importlib.util.spec_from_file_location(
        "compare_us_state_epa_AN_v2",
        ROOT / "scripts" / "compare_us_state_epa_AN_v2.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    epa = module.load_epa(Path(args.epa))

    note = "consistency check, not validation; Liang dry EF; indirect unchanged"
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "state",
                "before_soil_MMT",
                "v1_soil_MMT",
                "v2_soil_MMT",
                "v3_soil_MMT",
                "epa_2022_soil_Tg",
                "before_over_epa",
                "v1_over_epa",
                "v2_over_epa",
                "v3_over_epa",
                "note",
            ]
        )
        for variant in ("D_allocated", "disclosed", "reconstructed"):
            for state in STATES:
                epa_value = epa.get((state, "soil_N2O"))
                b = before.get((variant, state))
                vals = {name: results[name][0].get((variant, state)) for name in ("v1", "v2", "v3")}
                writer.writerow(
                    [
                        variant,
                        state,
                        fmt(b),
                        fmt(vals["v1"]),
                        fmt(vals["v2"]),
                        fmt(vals["v3"]),
                        fmt(epa_value),
                        ratio(b, epa_value),
                        ratio(vals["v1"], epa_value),
                        ratio(vals["v2"], epa_value),
                        ratio(vals["v3"], epa_value),
                        note,
                    ]
                )

    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["variant", "soil_MMT", "epa_2022_Tg", "soil_over_epa", "n_states", "note"])
        for name in ("v1", "v2", "v3"):
            total = 0.0
            official = 0.0
            n = 0
            for state in STATES:
                value = results[name][0].get(("D_allocated", state))
                epa_value = epa.get((state, "soil_N2O"))
                if value is None or epa_value is None:
                    continue
                total += value
                official += epa_value
                n += 1
            writer.writerow([f"D_allocated:{name}", fmt(total), fmt(official), ratio(total, official), n, note])

    with OUT_SENS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["column", "soil_MMT", "epa_2022_Tg", "soil_over_epa"])
        official = sum(epa[(state, "soil_N2O")] for state in STATES if state != "DC" and (state, "soil_N2O") in epa)
        for name in ("national_max", "coastal_ditch_only"):
            total = sum(
                results[name][0].get(("D_allocated", state), 0.0)
                for state in STATES
                if state != "DC"
            )
            writer.writerow([name, fmt(total), fmt(official), ratio(total, official)])
    print(f"wrote {OUT} and {OUT_NAT}")


if __name__ == "__main__":
    main()
