"""Compare the US drainage crosswalk with the published Canadian landform method.

Published ecodistrict Ftopo or FR_Topo numbers were not present in the
Rochette et al. 2008 or Liang et al. 2020 texts opened for this check.
This script therefore applies the published landform rule to Soil
Landscapes of Canada v3.2 and compares that computed landform fraction
with the same drainage definition used for HOLOS.N2O.fr_topo_us_drainage_v1.

Landform rule, Rochette et al. 2008 Part II Table 1, opened text:
- Hummocky and Ridged: depressions plus half of the lower landscape
- Level, Rolling, Terraced, Undulating: depressions only
- Inclined dissected and Steep: none

Drainage codes, CanSIS Soil Name Table drainage page opened 2026-12-31:
P poorly, VP very poorly, I imperfectly.

The primary drainage fraction is poorly plus very poorly drained, matching
the US primary definition. The sensitivity fraction adds imperfectly drained,
which is the class named in Liang's lowland description.

Rochette Ftopo also multiplies Pwet by Pcult. Pcult is not computed here,
because the census allocation used by Rochette was not opened. The landform
quantity reported is Pwet.

Region screens are ghgsim geographic windows, not published Ftopo units.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import math
import sqlite3
from collections import defaultdict
from pathlib import Path

from shapely import from_wkb

ROOT = Path(__file__).resolve().parents[1]
OUT_ECO = ROOT / "data" / "canada_ecodistrict_drainage_landform_AN_v1.csv"
OUT_SUM = ROOT / "data" / "canada_drainage_landform_comparison_AN_v1.csv"

CAT1 = {"H", "R"}  # Hummocky; Ridged. Table 1 groups hummocky with knoll and kettle.
CAT2 = {"L", "M", "T", "U"}  # Level, Rolling, Terraced, Undulating
NONE = {"I", "S"}  # Inclined dissected, Steep
POOR = {"P", "VP"}
POOR_OR_IMPERFECT = {"I", "P", "VP"}

# ghgsim screens. Not published Ftopo boundaries.
SCREENS = {
    "red_river_valley": {
        "provinces": {"MB"},
        "lon_min": -98.2,
        "lon_max": -96.5,
        "lat_min": 49.0,
        "lat_max": 50.5,
    },
    "southern_prairies": {
        "provinces": {"AB", "SK", "MB"},
        "lat_max": 52.0,
    },
    "southern_ontario": {
        "provinces": {"ON"},
        "lat_max": 45.5,
    },
}


def gpkg_wkb(blob: bytes) -> bytes:
    flags = blob[3]
    envelope = (flags >> 1) & 0x07
    sizes = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
    return blob[8 + sizes[envelope] :]


def load_centroids(gpkg: Path) -> dict[int, tuple[float, float, float, str]]:
    con = sqlite3.connect(gpkg)
    out = {}
    for poly_id, blob, area in con.execute(
        "SELECT POLY_ID, Shape, AREA FROM ca_all_slc_v3r2"
    ):
        if blob is None:
            continue
        geom = from_wkb(gpkg_wkb(blob))
        centroid = geom.centroid
        out[int(poly_id)] = (float(centroid.x), float(centroid.y), float(area or 0.0), "")
    con.close()
    return out


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def pearson(xs: list[float], ys: list[float]) -> str:
    n = len(xs)
    if n < 3:
        return ""
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return ""
    return f"{num / (dx * dy):.4f}"


def in_screen(province: str, lon: float, lat: float, spec: dict) -> bool:
    if province not in spec["provinces"]:
        return False
    if "lon_min" in spec and not (spec["lon_min"] <= lon <= spec["lon_max"]):
        return False
    if "lon_max" in spec and "lon_min" not in spec and lon > spec["lon_max"]:
        return False
    if "lat_min" in spec and lat < spec["lat_min"]:
        return False
    if "lat_max" in spec and lat > spec["lat_max"]:
        return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--canada-dir", default="/tmp/frtopo/canada")
    args = parser.parse_args()
    for path in (OUT_ECO, OUT_SUM):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    base = Path(args.canada_dir)
    centroids = load_centroids(base / "soil_landscapes_of_canada_v3r2.gpkg")
    polys = {int(row["POLY_ID"]): row for row in read_csv(base / "ca_all_slc_v3r2.csv")}
    eco_of = {int(row["ECO_ID"]): row["ECODISTRIC"] for row in read_csv(base / "ca_all_slc_v3r2_eft.csv")}
    drainage = {
        row["SOIL_ID"]: (row["DRAINAGE"] or "").strip()
        for row in read_csv(base / "ca_all_slc_v3r2_snt.csv")
    }

    # Landform Pwet from polygon-specific segment shares.
    land = defaultdict(lambda: {"dep": 0.0, "low": 0.0, "known": 0.0, "types": set()})
    province_of = {}
    for row in read_csv(base / "ca_all_slc_v3r2_lst.csv"):
        poly = int(row["POLY_ID"])
        province_of[poly] = row["PROVINCE"]
        share = float(row["PERCENT_"])
        kind = row["LF_TYPE"]
        segment = row["LF_SEGMENT"]
        bucket = land[poly]
        bucket["types"].add(kind)
        if kind in NONE:
            bucket["known"] += share
        elif kind in CAT1 or kind in CAT2:
            bucket["known"] += share
            if segment == "D":
                bucket["dep"] += share
            elif segment == "L" and kind in CAT1:
                bucket["low"] += share
        else:
            bucket["known"] += share

    drain = defaultdict(lambda: {"poor": 0.0, "poor_i": 0.0, "known": 0.0})
    for row in read_csv(base / "ca_all_slc_v3r2_cmp.csv"):
        poly = int(row["POLY_ID"])
        province_of.setdefault(poly, row["PROVINCE"])
        share = float(row["PERCENT_"])
        code = drainage.get(row["SOIL_ID"], "")
        if code in {"", "-"}:
            continue
        bucket = drain[poly]
        bucket["known"] += share
        if code in POOR:
            bucket["poor"] += share
        if code in POOR_OR_IMPERFECT:
            bucket["poor_i"] += share

    eco = defaultdict(
        lambda: {
            "area": 0.0,
            "pwet_area": 0.0,
            "poor_area": 0.0,
            "poor_i_area": 0.0,
            "n": 0,
            "screens": set(),
            "province": "",
        }
    )
    for poly, meta in polys.items():
        if poly not in centroids or poly not in land or poly not in drain:
            continue
        lon, lat, area, _ = centroids[poly]
        if area <= 0:
            area = float(meta.get("Shape_Area") or 0.0)
        if area <= 0:
            continue
        land_bucket = land[poly]
        drain_bucket = drain[poly]
        if land_bucket["known"] <= 0 or drain_bucket["known"] <= 0:
            continue
        pwet = (land_bucket["dep"] + 0.5 * land_bucket["low"]) / land_bucket["known"]
        poor = drain_bucket["poor"] / drain_bucket["known"]
        poor_i = drain_bucket["poor_i"] / drain_bucket["known"]
        eco_id = meta["ECO_ID"]
        ecodistrict = eco_of.get(int(eco_id), "")
        if not ecodistrict:
            continue
        province = province_of.get(poly, "")
        bucket = eco[ecodistrict]
        bucket["area"] += area
        bucket["pwet_area"] += pwet * area
        bucket["poor_area"] += poor * area
        bucket["poor_i_area"] += poor_i * area
        bucket["n"] += 1
        bucket["province"] = province
        for name, spec in SCREENS.items():
            if in_screen(province, lon, lat, spec):
                bucket["screens"].add(name)

    eco_fields = [
        "ecodistrict",
        "province",
        "n_polygons",
        "area",
        "landform_pwet",
        "drainage_poor_vp",
        "drainage_imperfect_poor_vp",
        "screens",
    ]
    rows = []
    for ecodistrict, bucket in sorted(eco.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0]):
        rows.append(
            {
                "ecodistrict": ecodistrict,
                "province": bucket["province"],
                "n_polygons": str(bucket["n"]),
                "area": f"{bucket['area']:.6f}",
                "landform_pwet": f"{bucket['pwet_area'] / bucket['area']:.6f}",
                "drainage_poor_vp": f"{bucket['poor_area'] / bucket['area']:.6f}",
                "drainage_imperfect_poor_vp": f"{bucket['poor_i_area'] / bucket['area']:.6f}",
                "screens": ";".join(sorted(bucket["screens"])),
            }
        )

    with OUT_ECO.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=eco_fields)
        writer.writeheader()
        writer.writerows(rows)

    groups = {"all_ecodistricts": rows}
    for name in SCREENS:
        groups[name] = [row for row in rows if name in row["screens"].split(";") and row["screens"]]

    with OUT_SUM.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "group",
                "n_ecodistricts",
                "drainage_definition",
                "pearson_vs_landform_pwet",
                "mean_drainage_minus_landform",
                "mean_landform_pwet",
                "mean_drainage",
                "published_ftopo_table",
                "note",
            ]
        )
        note = (
            "Published ecodistrict Ftopo or FR_Topo numbers were not in the opened "
            "Rochette 2008 or Liang 2020 texts. Landform Pwet is computed from SLC v3.2 "
            "with the Rochette Table 1 rule. Pcult is not applied."
        )
        for group, members in groups.items():
            for label, key in (
                ("poor_plus_very_poor", "drainage_poor_vp"),
                ("imperfect_poor_very_poor", "drainage_imperfect_poor_vp"),
            ):
                xs = [float(row[key]) for row in members]
                ys = [float(row["landform_pwet"]) for row in members]
                if not xs:
                    writer.writerow([group, 0, label, "", "", "", "", "not_found_in_opened_text", note])
                    continue
                bias = sum(x - y for x, y in zip(xs, ys)) / len(xs)
                writer.writerow(
                    [
                        group,
                        len(xs),
                        label,
                        pearson(xs, ys),
                        f"{bias:.6f}",
                        f"{sum(ys) / len(ys):.6f}",
                        f"{sum(xs) / len(xs):.6f}",
                        "not_found_in_opened_text",
                        note,
                    ]
                )
    print(f"wrote {OUT_ECO} rows {len(rows)} and {OUT_SUM}")


if __name__ == "__main__":
    main()
