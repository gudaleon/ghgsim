"""Compute the named ghgsim option HOLOS.N2O.fr_topo_us_drainage_v1.

This is a ghgsim drainage crosswalk. It is not a published Liang or Rochette
FR_Topo value.

Primary definition, approved for this derivation:
FR_Topo_US is the fraction of a county's CDL cultivated cells that fall on
SSURGO map units whose dominant drainage class is Poorly drained or Very
poorly drained. The dominant class is the drainage class of the component
with the largest comppct_r. A tie between different drainage classes leaves
that map unit out of both the numerator and the denominator.

Also written, and not the primary value:
- component-weighted poorly plus very poorly drained share
- sensitivity that adds Somewhat poorly drained
- hydric variant: dominant component hydric rating Yes

Cropland codes are the NASS CDL legend classes used in
scripts/derive_fr_topo_us_AN_v1.py. Class 61 fallow and class 176
grass/pasture are not cultivated classes in that set.

Map units come from the SoilWeb gSSURGO mukey WCS, FY2027, 30 m, EPSG:5070.
Drainage and hydric rating come from USDA Soil Data Access component rows.
The CDL is the 2022 30 m national grid, EPSG:5070. The two grids are not
assumed to share an origin; mukey cells are resampled to the CDL grid with
nearest neighbour.

Refuses to overwrite the output CSV.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window, from_bounds
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

ROOT = Path(__file__).resolve().parents[1]
GAP = ROOT / "data" / "us_dry_county_frtopo_gap_AN_v1.csv"
OUT = ROOT / "data" / "us_county_frtopo_drainage_AN_v1.csv"
SDA = "https://sdmdataaccess.sc.egov.usda.gov/Tabular/post.rest"
WCS = (
    "https://casoilresource.lawr.ucdavis.edu/cgi-bin/mapserv"
    "?map=/data1/website/wcs/mukey-grids.map&SERVICE=WCS&VERSION=2.0.1"
    "&REQUEST=GetCoverage&COVERAGEID=gssurgo&FORMAT=image/tiff"
    "&SUBSETTINGCRS=EPSG:5070&SUBSET=x({xmin},{xmax})&SUBSET=y({ymin},{ymax})"
)

CDL_CROP_CODES = frozenset(
    list(range(1, 61))
    + [66, 67, 68, 69, 70, 71, 72, 74, 75, 76, 77]
    + list(range(204, 251))
    + [254]
)
POOR = frozenset({"Poorly drained", "Very poorly drained"})
POOR_OR_SOMEWHAT = POOR | {"Somewhat poorly drained"}
TILE = 3000


def sda(query: str) -> list[list[str]]:
    body = urllib.parse.urlencode({"query": query, "format": "JSON+COLUMNNAME"}).encode()
    req = urllib.request.Request(SDA, data=body, headers={"User-Agent": "ghgsim-research"})
    with urllib.request.urlopen(req, timeout=180) as response:
        payload = json.loads(response.read().decode())
    table = payload.get("Table") or []
    if not table:
        return []
    # JSON+COLUMNNAME returns the header as the first row.
    return table[1:]


def load_dry() -> dict[str, dict[str, str]]:
    out = {}
    with GAP.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["dry_hargreaves"] == "yes":
                out[row["fips"]] = row
    return out


def load_county_geoms(path: Path, wanted: set[str]) -> dict[str, object]:
    reader = shapefile.Reader(str(path))
    fields = [field[0] for field in reader.fields[1:]]
    transformer = Transformer.from_crs("EPSG:4269", "EPSG:5070", always_xy=True)
    out = {}
    for item in reader.iterShapeRecords():
        record = dict(zip(fields, item.record, strict=True))
        geoid = str(record.get("GEOID") or "")
        if geoid not in wanted:
            continue
        geom = shape(item.shape.__geo_interface__)
        out[geoid] = shp_transform(transformer.transform, geom)
    return out


def fetch_components(mukeys: list[int], cache: dict[int, dict]) -> None:
    missing = [key for key in mukeys if key not in cache and key != 0]
    for start in range(0, len(missing), 250):
        chunk = missing[start : start + 250]
        key_list = ",".join(str(key) for key in chunk)
        rows = sda(
            "SELECT mukey, drainagecl, hydricrating, comppct_r FROM component "
            f"WHERE mukey IN ({key_list})"
        )
        grouped: dict[int, list[tuple[str, str, float]]] = defaultdict(list)
        for mukey, drainage, hydric, pct in rows:
            try:
                share = float(pct)
            except (TypeError, ValueError):
                continue
            grouped[int(mukey)].append((drainage or "", hydric or "", share))
        for key in chunk:
            cache[key] = summarize(grouped.get(key) or [])


def summarize(components: list[tuple[str, str, float]]) -> dict:
    if not components:
        return {"status": "no_component"}
    total = sum(item[2] for item in components)
    if total <= 0:
        return {"status": "no_component_percent"}
    best = max(item[2] for item in components)
    leaders = [item for item in components if item[2] == best]
    drain_set = {item[0] for item in leaders}
    hydric_set = {item[1] for item in leaders}
    poor_share = sum(item[2] for item in components if item[0] in POOR) / total
    poor_or_somewhat = sum(item[2] for item in components if item[0] in POOR_OR_SOMEWHAT) / total
    hydric_share = sum(item[2] for item in components if item[1] == "Yes") / total
    if len(drain_set) != 1 or "" in drain_set:
        dominant = ""
        status = "dominant_drainage_tie_or_missing"
    else:
        dominant = next(iter(drain_set))
        status = "dominant_drainage"
    if len(hydric_set) != 1 or "" in hydric_set:
        hydric = ""
    else:
        hydric = next(iter(hydric_set))
    return {
        "status": status,
        "dominant": dominant,
        "hydric": hydric,
        "poor_share": poor_share,
        "poor_or_somewhat_share": poor_or_somewhat,
        "hydric_share": hydric_share,
    }


def download_mukey(bounds, dest: Path) -> None:
    xmin, ymin, xmax, ymax = bounds
    url = WCS.format(xmin=xmin, ymin=ymin, xmax=xmax, ymax=ymax)
    last_error = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ghgsim-research"})
            with urllib.request.urlopen(req, timeout=180) as response:
                dest.write_bytes(response.read())
            with rasterio.open(dest) as src:
                if src.width < 1 or src.height < 1:
                    raise RuntimeError("empty mukey coverage")
            return
        except Exception as exc:  # noqa: BLE001 - retry public WCS failures
            last_error = exc
            time.sleep(2 ** attempt)
    raise RuntimeError(f"mukey WCS failed for {bounds}: {last_error}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cdl", default="/tmp/frtopo/2022_30m_cdls.tif")
    parser.add_argument("--counties", default="/tmp/frtopo/county/tl_2022_us_county.shp")
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--fips", nargs="*", default=None)
    parser.add_argument("--tile", type=int, default=TILE)
    args = parser.parse_args()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")

    dry = load_dry()
    if args.fips:
        dry = {fips: dry[fips] for fips in args.fips}
    geoms = load_county_geoms(Path(args.counties), set(dry))
    missing_geom = sorted(set(dry) - set(geoms))

    cdl = rasterio.open(args.cdl)
    # County index starts at 1. Zero means outside the requested counties.
    fips_list = sorted(geoms)
    index_of = {fips: i + 1 for i, fips in enumerate(fips_list)}

    counts = {
        fips: {
            "crop": 0,
            "crop_with_mukey": 0,
            "dominant_known": 0,
            "poor": 0,
            "poor_or_somewhat": 0,
            "hydric": 0,
            "tie_or_missing": 0,
            "poor_share_sum": 0.0,
            "poor_or_somewhat_share_sum": 0.0,
            "hydric_share_sum": 0.0,
            "component_known": 0,
        }
        for fips in fips_list
    }
    cache: dict[int, dict] = {}
    tmp = Path("/tmp/frtopo/wcs_tiles")
    tmp.mkdir(parents=True, exist_ok=True)

    height, width = cdl.height, cdl.width
    tiles = 0
    for row0 in range(0, height, args.tile):
        for col0 in range(0, width, args.tile):
            win_h = min(args.tile, height - row0)
            win_w = min(args.tile, width - col0)
            window = Window(col0, row0, win_w, win_h)
            bounds = array_bounds(win_h, win_w, cdl.window_transform(window))
            # Skip tiles that miss every requested county.
            hit = [
                fips
                for fips, geom in geoms.items()
                if geom.bounds[0] < bounds[2]
                and geom.bounds[2] > bounds[0]
                and geom.bounds[1] < bounds[3]
                and geom.bounds[3] > bounds[1]
            ]
            if not hit:
                continue
            tiles += 1
            cdl_tile = cdl.read(1, window=window)
            crop = np.isin(cdl_tile, list(CDL_CROP_CODES))
            if not crop.any():
                continue
            tile_path = tmp / f"mukey_{row0}_{col0}.tif"
            download_mukey(bounds, tile_path)
            mukey = np.zeros((win_h, win_w), dtype=np.float32)
            with rasterio.open(tile_path) as src:
                reproject(
                    source=rasterio.band(src, 1),
                    destination=mukey,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=cdl.window_transform(window),
                    dst_crs=cdl.crs,
                    resampling=Resampling.nearest,
                    dst_nodata=0,
                )
            tile_path.unlink(missing_ok=True)
            shapes = [(geoms[fips], index_of[fips]) for fips in hit]
            county_tile = rasterize(
                shapes,
                out_shape=(win_h, win_w),
                transform=cdl.window_transform(window),
                fill=0,
                dtype="int32",
            )
            mukey_i = np.rint(mukey).astype(np.int64)
            needed = np.unique(mukey_i[crop & (county_tile > 0) & (mukey_i > 0)])
            fetch_components([int(key) for key in needed], cache)

            for fips in hit:
                mask = crop & (county_tile == index_of[fips])
                if not mask.any():
                    continue
                bucket = counts[fips]
                bucket["crop"] += int(mask.sum())
                keys = mukey_i[mask]
                for key in keys:
                    key = int(key)
                    if key <= 0:
                        continue
                    bucket["crop_with_mukey"] += 1
                    info = cache.get(key) or {"status": "no_component"}
                    if info.get("status") == "dominant_drainage":
                        bucket["dominant_known"] += 1
                        if info["dominant"] in POOR:
                            bucket["poor"] += 1
                        if info["dominant"] in POOR_OR_SOMEWHAT:
                            bucket["poor_or_somewhat"] += 1
                        if info.get("hydric") == "Yes":
                            bucket["hydric"] += 1
                    else:
                        bucket["tie_or_missing"] += 1
                    if "poor_share" in info:
                        bucket["component_known"] += 1
                        bucket["poor_share_sum"] += info["poor_share"]
                        bucket["poor_or_somewhat_share_sum"] += info["poor_or_somewhat_share"]
                        bucket["hydric_share_sum"] += info["hydric_share"]
            if tiles % 10 == 0:
                print(f"tiles processed {tiles} mukeys cached {len(cache)}", flush=True)

    cdl.close()

    fieldnames = [
        "fips",
        "state",
        "county",
        "p_over_pe_hargreaves",
        "method",
        "fr_topo_us",
        "fr_topo_status",
        "component_weighted_poor",
        "sensitivity_somewhat_poor",
        "hydric_dominant",
        "hydric_component_weighted",
        "cdl_crop_cells",
        "crop_cells_with_mukey",
        "dominant_known_cells",
        "tie_or_missing_cells",
        "reason",
    ]
    rows = []
    assigned = 0
    for fips, meta in sorted(dry.items()):
        bucket = counts.get(fips)
        row = {
            "fips": fips,
            "state": meta["state"],
            "county": meta["county"],
            "p_over_pe_hargreaves": meta["p_over_pe_hargreaves"],
            "method": "HOLOS.N2O.fr_topo_us_drainage_v1",
            "fr_topo_us": "",
            "fr_topo_status": "not_computed",
            "component_weighted_poor": "",
            "sensitivity_somewhat_poor": "",
            "hydric_dominant": "",
            "hydric_component_weighted": "",
            "cdl_crop_cells": "",
            "crop_cells_with_mukey": "",
            "dominant_known_cells": "",
            "tie_or_missing_cells": "",
            "reason": "",
        }
        if fips in missing_geom:
            row["reason"] = "County geometry missing from the Census shapefile."
        elif bucket is None or bucket["crop"] == 0:
            row["reason"] = (
                "No CDL cultivated cells inside the county on the 2022 CONUS CDL grid. "
                "Alaska and Hawaii lie outside that grid."
            )
        elif bucket["dominant_known"] == 0:
            row["cdl_crop_cells"] = str(bucket["crop"])
            row["reason"] = "Cultivated cells were present, but no map unit had a unique dominant drainage class."
        else:
            denom = bucket["dominant_known"]
            row["fr_topo_us"] = f"{bucket['poor'] / denom:.6f}"
            row["fr_topo_status"] = "computed"
            row["sensitivity_somewhat_poor"] = f"{bucket['poor_or_somewhat'] / denom:.6f}"
            row["hydric_dominant"] = f"{bucket['hydric'] / denom:.6f}"
            if bucket["component_known"]:
                row["component_weighted_poor"] = f"{bucket['poor_share_sum'] / bucket['component_known']:.6f}"
                row["hydric_component_weighted"] = f"{bucket['hydric_share_sum'] / bucket['component_known']:.6f}"
            row["cdl_crop_cells"] = str(bucket["crop"])
            row["crop_cells_with_mukey"] = str(bucket["crop_with_mukey"])
            row["dominant_known_cells"] = str(bucket["dominant_known"])
            row["tie_or_missing_cells"] = str(bucket["tie_or_missing"])
            row["reason"] = (
                "ghgsim drainage crosswalk HOLOS.N2O.fr_topo_us_drainage_v1. "
                "Not a published Liang or Rochette value."
            )
            assigned += 1
        rows.append(row)

    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out} rows {len(rows)} computed {assigned} tiles {tiles}")


if __name__ == "__main__":
    main()
