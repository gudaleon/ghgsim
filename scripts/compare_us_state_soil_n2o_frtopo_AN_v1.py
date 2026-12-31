"""State soil N2O consistency check after the FR_Topo derivation.

Consistency check, not validation. Reruns only the soil N2O comparison.
The county Tier 1 results do not use FR_Topo. If the FR_Topo file has no
assigned values, the soil ratios stay the IPCC Tier 1 ratios and the Liang
dry-region EF is not computed.

Refuses to overwrite outputs.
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
FRTOPO = ROOT / "data" / "us_county_frtopo_AN_v1.csv"
OUT = ROOT / "data" / "us_state_soil_n2o_frtopo_AN_v1.csv"
OUT_NAT = ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v1.csv"
STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN "
    "MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA "
    "WV WI WY"
).split()


def ratio(numer: float | None, denom: float | None) -> str:
    if numer is None or denom is None or denom == 0.0:
        return ""
    return f"{numer / denom:.4f}"


def fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"


def load_epa_soil(path: Path) -> dict[str, float]:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["Data by UNFCCC-IPCC Sectors"]
    rows = sheet.iter_rows(values_only=True)
    header = list(next(rows))
    year_idx = header.index("Y2022")
    # Same leaf rule as compare_us_state_epa_AN_v2.py: sub_category_1 filled.
    geo_idx = header.index("State") if "State" in header else 0
    out: dict[str, float] = defaultdict(float)
    # Column positions are discovered from the header names used by the
    # earlier script's loader. Fall back to the known layout if needed.
    names = [str(item) if item is not None else "" for item in header]
    try:
        sub_idx = names.index("sub_category_1")
    except ValueError:
        sub_idx = None
    sector_idx = None
    for candidate in ("Sector", "category", "Category"):
        if candidate in names:
            sector_idx = names.index(candidate)
            break
    for row in rows:
        if sub_idx is not None and not row[sub_idx]:
            continue
        label = " ".join(str(cell) for cell in row[:8] if cell)
        if "Direct and indirect N2O emissions from agricultural soils" not in label and (
            sector_idx is None
            or str(row[sector_idx]) != "Direct and indirect N2O emissions from agricultural soils"
        ):
            # The earlier loader keys soil rows from the sector label. Keep
            # the same text match used there.
            joined = " | ".join("" if cell is None else str(cell) for cell in row)
            if "Direct and indirect N2O emissions from agricultural soils" not in joined:
                continue
        geo = str(row[geo_idx])
        amount = row[year_idx]
        if amount in (None, ""):
            continue
        out[geo] += float(amount)
    workbook.close()
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epa", default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx")
    args = parser.parse_args()
    for path in (OUT, OUT_NAT):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    assigned = 0
    checked = 0
    if FRTOPO.exists():
        with FRTOPO.open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                checked += 1
                if row.get("fr_topo"):
                    assigned += 1

    county: dict[tuple[str, str], float] = defaultdict(float)
    direct: dict[tuple[str, str], float] = defaultdict(float)
    indirect: dict[tuple[str, str], float] = defaultdict(float)
    with gzip.open(COUNTY, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            source = row["source"]
            if not source.startswith("soil_n2o"):
                continue
            amount = float(row["t_co2e_2019"]) / 1_000_000.0
            key = (row["variant"], row["state"])
            county[key] += amount
            if source == "soil_n2o_direct":
                direct[key] += amount
            elif source in ("soil_n2o_indirect_vol", "soil_n2o_indirect_leach"):
                indirect[key] += amount

    # Reuse the earlier EPA loader so the soil denominator matches AN_v2.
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
        "consistency check, not validation; FR_Topo assigned for "
        f"{assigned} of {checked} derived counties; Liang dry EF not applied"
    )
    variants = ("D_allocated", "disclosed", "reconstructed")
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "state",
                "ghgsim_2019_soil_MMT",
                "epa_2022_soil_Tg",
                "ghgsim_2019_over_epa",
                "fr_topo_assigned_counties",
                "note",
            ]
        )
        for variant in variants:
            for state in STATES:
                ghg = county.get((variant, state))
                official = epa.get((state, "soil_N2O"))
                writer.writerow(
                    [variant, state, fmt(ghg), fmt(official), ratio(ghg, official), assigned, note]
                )

    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "variant",
                "ghgsim_2019_MMT",
                "epa_2022_Tg",
                "ghgsim_2019_over_epa",
                "n_states",
                "fr_topo_assigned_counties",
                "note",
            ]
        )
        pieces = (
            ("soil_N2O", county, "soil_N2O"),
            ("soil_direct", direct, "soil_direct"),
            ("soil_indirect", indirect, "soil_indirect"),
        )
        for variant in variants:
            for piece, ghg_map, epa_key in pieces:
                ghg = 0.0
                official = 0.0
                n = 0
                for state in STATES:
                    value = ghg_map.get((variant, state))
                    epa_value = epa.get((state, epa_key))
                    if value is None or epa_value is None:
                        continue
                    ghg += value
                    official += epa_value
                    n += 1
                writer.writerow(
                    [f"{variant}:{piece}", fmt(ghg), fmt(official), ratio(ghg, official), n, assigned, note]
                )
    print(f"wrote {OUT} and {OUT_NAT}; fr_topo assigned {assigned}")


if __name__ == "__main__":
    main()
