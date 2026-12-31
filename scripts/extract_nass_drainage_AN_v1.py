"""Extract county tile and ditch drainage acres from NASS census bulk files.

Sources, opened 2026-12-31:
- USDA NASS Quick Stats census bulk files
  https://www.nass.usda.gov/sites/default/files/datasets/qs.census2022.txt.gz
  https://www.nass.usda.gov/sites/default/files/datasets/qs.census2017.txt.gz
- Published tables for the same items:
  2022 Census of Agriculture, Volume 1, Chapter 2, Table 41, Land Use Practices
  2022 Census of Agriculture, Volume 1, Chapter 1, Table 47, Land Use Practices
  2017 Census of Agriculture county Table 41 and US Table 47

Items kept:
- PRACTICES, LAND USE, DRAINED BY TILE - ACRES
- PRACTICES, LAND USE, DRAINED BY ARTIFICIAL DITCHES - ACRES

Withheld cells marked (D) are kept as withheld. They are not imputed.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "us_county_nass_drainage_AN_v1.csv"
OUT_NAT = ROOT / "data" / "us_nass_drainage_national_AN_v1.csv"

ITEMS = {
    "PRACTICES, LAND USE, DRAINED BY TILE - ACRES": "tile_acres",
    "PRACTICES, LAND USE, DRAINED BY ARTIFICIAL DITCHES - ACRES": "ditch_acres",
}


def parse_value(raw: str) -> tuple[str, str]:
    text = raw.strip()
    if text == "(D)":
        return "", "withheld"
    if text == "":
        return "", "missing"
    return text.replace(",", ""), "disclosed"


def read_census(path: Path, year: str) -> tuple[dict[str, dict[str, tuple[str, str]]], dict[str, str]]:
    counties: dict[str, dict[str, tuple[str, str]]] = {}
    national: dict[str, str] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        index = {name: header.index(name) for name in (
            "SHORT_DESC", "AGG_LEVEL_DESC", "YEAR", "DOMAIN_DESC",
            "STATE_FIPS_CODE", "COUNTY_CODE", "STATE_ALPHA", "COUNTY_NAME", "VALUE",
        )}
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if parts[index["YEAR"]] != year or parts[index["DOMAIN_DESC"]] != "TOTAL":
                continue
            item = ITEMS.get(parts[index["SHORT_DESC"]])
            if item is None:
                continue
            level = parts[index["AGG_LEVEL_DESC"]]
            value, status = parse_value(parts[index["VALUE"]])
            if level == "NATIONAL":
                national[item] = value
                national[item + "_status"] = status
            elif level == "COUNTY":
                state = parts[index["STATE_FIPS_CODE"]].zfill(2)
                county = parts[index["COUNTY_CODE"]].zfill(3)
                if not county.isdigit() or county == "000":
                    continue
                fips = state + county
                row = counties.setdefault(
                    fips,
                    {
                        "state": parts[index["STATE_ALPHA"]],
                        "county": parts[index["COUNTY_NAME"]],
                    },
                )
                row[item] = value
                row[item + "_status"] = status
    return counties, national


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--census2022", default="/tmp/drain/qs.census2022.txt.gz")
    parser.add_argument("--census2017", default="/tmp/drain/qs.census2017.txt.gz")
    args = parser.parse_args()
    for path in (OUT, OUT_NAT):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    c2022, n2022 = read_census(Path(args.census2022), "2022")
    c2017, n2017 = read_census(Path(args.census2017), "2017")
    fips_all = sorted(set(c2022) | set(c2017))

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "fips",
                "state",
                "county",
                "tile_acres_2022",
                "tile_status_2022",
                "ditch_acres_2022",
                "ditch_status_2022",
                "tile_acres_2017",
                "tile_status_2017",
                "ditch_acres_2017",
                "ditch_status_2017",
                "source",
            ]
        )
        source = (
            "USDA NASS Census of Agriculture Quick Stats bulk files; "
            "2022 and 2017 Volume 1 Chapter 2 Table 41"
        )
        for fips in fips_all:
            a = c2022.get(fips, {})
            b = c2017.get(fips, {})
            writer.writerow(
                [
                    fips,
                    a.get("state") or b.get("state") or "",
                    a.get("county") or b.get("county") or "",
                    a.get("tile_acres", ""),
                    a.get("tile_acres_status", "absent"),
                    a.get("ditch_acres", ""),
                    a.get("ditch_acres_status", "absent"),
                    b.get("tile_acres", ""),
                    b.get("tile_acres_status", "absent"),
                    b.get("ditch_acres", ""),
                    b.get("ditch_acres_status", "absent"),
                    source,
                ]
            )

    with OUT_NAT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["year", "item", "acres", "status", "table"])
        writer.writerow(["2022", "tile_acres", n2022.get("tile_acres", ""), n2022.get("tile_acres_status", ""), "Chapter 1 Table 47"])
        writer.writerow(["2022", "ditch_acres", n2022.get("ditch_acres", ""), n2022.get("ditch_acres_status", ""), "Chapter 1 Table 47"])
        writer.writerow(["2017", "tile_acres", n2017.get("tile_acres", ""), n2017.get("tile_acres_status", ""), "Chapter 1 Table 47"])
        writer.writerow(["2017", "ditch_acres", n2017.get("ditch_acres", ""), n2017.get("ditch_acres_status", ""), "Chapter 1 Table 47"])
    print(f"wrote {OUT} counties {len(fips_all)}")
    print("2022 national", n2022)
    print("2017 national", n2017)


if __name__ == "__main__":
    main()
