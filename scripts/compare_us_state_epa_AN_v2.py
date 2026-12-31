"""State consistency check: county Tier 1 results aggregated to states vs EPA.

Mirrors the national county comparison in docs/US_COUNTY_RUN_AN_v2.md:
AR5 (CH4 28, N2O 265), ratio = ghgsim / official, no tolerance and no pass/fail.
This is a consistency check, not validation.

EPA file: AllStateGHGData90-22_v082924.xlsx, sheet
"Data by UNFCCC-IPCC Sectors", column Y2022. The units column says Tg. The
50-state sums of the 2022 agriculture leaves match the published national
magnitudes in MMT CO2e, so the comparison treats those cells as Tg CO2e.
Leaf rows only: a row is kept when sub_category_1 is filled, so a parent
total is not added again.

ghgsim county results do not label cropland or grassland. EPA soil rows do.
Those two splits are reported side by side. No cropland/grassland ratio is
computed for ghgsim.

AN_v2: a missing soil leaching or volatilization row in a state that has direct soil rows is treated as zero, because the county file omits zero rows. AN_v1 left those indirect cells blank. Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
from collections import defaultdict
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
OUT = ROOT / "data" / "us_state_epa_consistency_AN_v2.csv"
OUT_SOIL = ROOT / "data" / "us_state_soil_n2o_breakdown_AN_v2.csv"
OUT_NAT = ROOT / "data" / "us_state_epa_consistency_national_AN_v2.csv"

GWP = {"CH4": 28.0, "N2O": 265.0}
SRC = {
    "enteric": "enteric_CH4",
    "manure_ch4": "manure_CH4",
    "manure_n2o_direct": "manure_N2O",
    "manure_n2o_indirect_vol": "manure_N2O",
    "manure_n2o_indirect_leach": "manure_N2O",
    "soil_n2o_direct": "soil_N2O",
    "soil_n2o_indirect_vol": "soil_N2O",
    "soil_n2o_indirect_leach": "soil_N2O",
}
STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY"
).split()
EPA_SUB = {
    "Enteric Fermentation": "enteric_CH4",
    "Manure Management": "manure",
    "Direct and indirect N2O emissions from agricultural soils": "soil_N2O",
}


def _ratio(numer: float | None, denom: float | None) -> str:
    if numer is None or denom is None or denom == 0.0:
        return ""
    return f"{numer / denom:.4f}"


def _fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"


def load_epa(path: Path) -> dict[tuple[str, str], float]:
    """Return {(geo, bucket): Tg CO2e} for 2022 agriculture leaves."""
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["Data by UNFCCC-IPCC Sectors"]
    rows = sheet.iter_rows(values_only=True)
    header = list(next(rows))
    year_idx = header.index("Y2022")
    out: dict[tuple[str, str], float] = defaultdict(float)
    for row in rows:
        if row[0] != "Agriculture" or row[11] not in STATES:
            continue
        subsector = row[1]
        if subsector not in EPA_SUB or row[3] is None:
            continue
        value = row[year_idx]
        if value in (None, "", "NE", "IE", "NO", "NA"):
            continue
        gas = row[14]
        amount = float(value)
        geo = row[11]
        if subsector == "Enteric Fermentation" and gas == "Methane":
            out[(geo, "enteric_CH4")] += amount
        elif subsector == "Manure Management" and gas == "Methane":
            out[(geo, "manure_CH4")] += amount
        elif subsector == "Manure Management" and gas == "Nitrous Oxide":
            out[(geo, "manure_N2O")] += amount
        elif subsector.startswith("Direct"):
            land = row[3]
            split = row[4]
            out[(geo, "soil_N2O")] += amount
            out[(geo, f"soil_{land}_{split}")] += amount
            if split == "Direct":
                out[(geo, "soil_direct")] += amount
            elif split == "Indirect":
                out[(geo, "soil_indirect")] += amount
    workbook.close()
    return out


def load_county() -> dict[tuple[str, str, str, str], float]:
    """Return {(variant, state, guideline, bucket): MMT CO2e}."""
    out: dict[tuple[str, str, str, str], float] = defaultdict(float)
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            bucket = SRC[row["source"]]
            state = row["state"]
            variant = row["variant"]
            for guideline, column in (("2006", "t_co2e_2006"), ("2019", "t_co2e_2019")):
                mmt = float(row[column]) / 1_000_000.0
                out[(variant, state, guideline, bucket)] += mmt
                out[(variant, state, guideline, "total_in_scope")] += mmt
                if row["source"].startswith("soil_n2o"):
                    out[(variant, state, guideline, row["source"])] += mmt
                    category = row["category"]
                    source_key = (
                        "crop_residue"
                        if category.startswith("crop_residue")
                        else category
                    )
                    out[(variant, state, guideline, f"soil_src_{source_key}")] += mmt
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--epa",
        default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx",
        help="Path to AllStateGHGData90-22_v082924.xlsx",
    )
    args = parser.parse_args()
    for path in (OUT, OUT_SOIL, OUT_NAT):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")
    epa_path = Path(args.epa)
    if not epa_path.exists():
        raise SystemExit(f"EPA workbook not found: {epa_path}")

    epa = load_epa(epa_path)
    county = load_county()
    variants = ("D_allocated", "disclosed", "reconstructed")
    categories = ("enteric_CH4", "manure_CH4", "manure_N2O", "soil_N2O", "total_in_scope")

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "state",
                "category",
                "ghgsim_2006_MMT_CO2e",
                "ghgsim_2019_MMT_CO2e",
                "epa_2022_Tg_CO2e",
                "ghgsim_2006_over_epa",
                "ghgsim_2019_over_epa",
                "note",
            ]
        )
        for variant in variants:
            for state in STATES:
                for category in categories:
                    g6 = county.get((variant, state, "2006", category))
                    g9 = county.get((variant, state, "2019", category))
                    if category == "total_in_scope":
                        official = None
                        parts = [
                            epa.get((state, name))
                            for name in (
                                "enteric_CH4",
                                "manure_CH4",
                                "manure_N2O",
                                "soil_N2O",
                            )
                        ]
                        if all(part is not None for part in parts):
                            official = sum(parts)  # type: ignore[arg-type]
                    else:
                        official = epa.get((state, category))
                    note = "consistency check, not validation"
                    if g6 is None and g9 is None:
                        note = "no county Tier 1 result for this state"
                    writer.writerow(
                        [
                            variant,
                            state,
                            category,
                            _fmt(g6),
                            _fmt(g9),
                            _fmt(official),
                            _ratio(g6, official),
                            _ratio(g9, official),
                            note,
                        ]
                    )

    soil_sources = (
        "synthetic_N",
        "manure_N_applied",
        "PRP_N_cattle_swine_poultry",
        "PRP_N_sheep_other",
        "crop_residue",
    )
    with OUT_SOIL.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "state",
                "ghgsim_2019_direct_MMT",
                "ghgsim_2019_indirect_vol_MMT",
                "ghgsim_2019_indirect_leach_MMT",
                "ghgsim_2019_indirect_MMT",
                "ghgsim_2019_soil_MMT",
                "epa_cropland_direct_Tg",
                "epa_cropland_indirect_Tg",
                "epa_grassland_direct_Tg",
                "epa_grassland_indirect_Tg",
                "epa_direct_Tg",
                "epa_indirect_Tg",
                "epa_soil_Tg",
                "ghgsim_direct_over_epa_direct",
                "ghgsim_indirect_over_epa_indirect",
                "ghgsim_soil_over_epa_soil",
                "ghgsim_src_synthetic_N",
                "ghgsim_src_manure_N_applied",
                "ghgsim_src_PRP_cattle_swine_poultry",
                "ghgsim_src_PRP_sheep_other",
                "ghgsim_src_crop_residue",
                "cropland_grassland_note",
            ]
        )
        for variant in variants:
            for state in STATES:
                direct = county.get((variant, state, "2019", "soil_n2o_direct"))
                vol = county.get((variant, state, "2019", "soil_n2o_indirect_vol"))
                leach = county.get((variant, state, "2019", "soil_n2o_indirect_leach"))
                # The county file omits a zero row. A state with direct soil
                # rows and no leaching rows has leaching 0, not a missing state.
                indirect = None
                soil = None
                if direct is not None:
                    indirect = (vol or 0.0) + (leach or 0.0)
                    soil = direct + indirect
                epa_direct = epa.get((state, "soil_direct"))
                epa_indirect = epa.get((state, "soil_indirect"))
                epa_soil = epa.get((state, "soil_N2O"))
                writer.writerow(
                    [
                        variant,
                        state,
                        _fmt(direct),
                        _fmt(vol),
                        _fmt(leach),
                        _fmt(indirect),
                        _fmt(soil),
                        _fmt(epa.get((state, "soil_Cropland_Direct"))),
                        _fmt(epa.get((state, "soil_Cropland_Indirect"))),
                        _fmt(epa.get((state, "soil_Grassland_Direct"))),
                        _fmt(epa.get((state, "soil_Grassland_Indirect"))),
                        _fmt(epa_direct),
                        _fmt(epa_indirect),
                        _fmt(epa_soil),
                        _ratio(direct, epa_direct),
                        _ratio(indirect, epa_indirect),
                        _ratio(soil, epa_soil),
                        *[
                            _fmt(county.get((variant, state, "2019", f"soil_src_{name}")))
                            for name in soil_sources
                        ],
                        "ghgsim county results have no cropland/grassland label; EPA split is reported beside them",
                    ]
                )

    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "category",
                "ghgsim_2006_MMT_CO2e",
                "ghgsim_2019_MMT_CO2e",
                "epa_2022_Tg_CO2e",
                "ghgsim_2006_over_epa",
                "ghgsim_2019_over_epa",
                "states_in_ghgsim_sum",
            ]
        )
        for variant in variants:
            for category in categories:
                g6 = 0.0
                g9 = 0.0
                official = 0.0
                n_states = 0
                for state in STATES:
                    left6 = county.get((variant, state, "2006", category))
                    left9 = county.get((variant, state, "2019", category))
                    if category == "total_in_scope":
                        parts = [
                            epa.get((state, name))
                            for name in (
                                "enteric_CH4",
                                "manure_CH4",
                                "manure_N2O",
                                "soil_N2O",
                            )
                        ]
                        right = sum(parts) if all(p is not None for p in parts) else None
                    else:
                        right = epa.get((state, category))
                    if left6 is None or left9 is None or right is None:
                        continue
                    g6 += left6
                    g9 += left9
                    official += right
                    n_states += 1
                writer.writerow(
                    [
                        variant,
                        category,
                        _fmt(g6),
                        _fmt(g9),
                        _fmt(official),
                        _ratio(g6, official),
                        _ratio(g9, official),
                        n_states,
                    ]
                )
            # Soil split national, 2019 headline pieces.
            for label, left_key, right_key in (
                ("soil_direct", "soil_n2o_direct", "soil_direct"),
                ("soil_indirect", None, "soil_indirect"),
            ):
                left = 0.0
                right = 0.0
                n_states = 0
                for state in STATES:
                    if left_key is None:
                        vol = county.get((variant, state, "2019", "soil_n2o_indirect_vol"))
                        leach = county.get((variant, state, "2019", "soil_n2o_indirect_leach"))
                        direct = county.get((variant, state, "2019", "soil_n2o_direct"))
                        piece = None if direct is None else (vol or 0.0) + (leach or 0.0)
                    else:
                        piece = county.get((variant, state, "2019", left_key))
                    official = epa.get((state, right_key))
                    if piece is None or official is None:
                        continue
                    left += piece
                    right += official
                    n_states += 1
                writer.writerow(
                    [
                        variant,
                        label,
                        "",
                        _fmt(left),
                        _fmt(right),
                        "",
                        _ratio(left, right),
                        n_states,
                    ]
                )
    print(f"wrote {OUT}")
    print(f"wrote {OUT_SOIL}")
    print(f"wrote {OUT_NAT}")


if __name__ == "__main__":
    main()
