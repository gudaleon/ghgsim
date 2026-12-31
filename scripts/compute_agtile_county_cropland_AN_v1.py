"""County share of CDL cultivated cells that AgTile-US marks as tile drained.

AgTile-US: Valayamkunnath, Barlage, Chen, Gochis, and Franz. 2020.
Mapping of 30-meter resolution tile-drained croplands using a geospatial
modeling approach. Scientific Data 7:257. doi:10.1038/s41597-020-00596-x.
The opened raster is a 30 m binary map, value 1 tile-drained and 0 otherwise,
Albers USGS, read from the figshare TIFF.

This is a sensitivity input. It is not the primary FR_Topo correction.
The map allocates 2017 census tile acres. It does not observe 2022 drainage,
and this script does not intersect AgTile with SSURGO drainage class.

Cropland codes match scripts/derive_fr_topo_us_AN_v1.py.
AgTile cells are resampled to the 2022 CDL grid with nearest neighbour.
Connecticut uses the 2021 county file, matching the FR_Topo county list.
Refuses to overwrite the output.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

ROOT = Path(__file__).resolve().parents[1]
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v2.csv"
OUT = ROOT / "data" / "us_county_agtile_cropland_AN_v1.csv"
CDL_CROP_CODES = frozenset(
    list(range(1, 61))
    + list(range(66, 73))
    + list(range(74, 78))
    + list(range(204, 251))
    + [254]
)
TILE = 2048


def load_geoms(path: Path, wanted: set[str], dst_crs) -> dict[str, object]:
    reader = shapefile.Reader(str(path))
    fields = [field[0] for field in reader.fields[1:]]
    transformer = None
    geoms = {}
    src_crs = None
    prj = path.with_suffix(".prj")
    if prj.exists():
        src_crs = prj.read_text()
    if src_crs:
        transformer = Transformer.from_crs(src_crs, dst_crs, always_xy=True)
    for record, shp in zip(reader.records(), reader.shapes()):
        attrs = dict(zip(fields, record))
        fips = str(attrs.get("GEOID") or attrs.get("GEOID20") or "")
        if fips not in wanted:
            continue
        geom = shape(shp.__geo_interface__)
        if transformer is not None:
            geom = shp_transform(transformer.transform, geom)
        geoms[fips] = geom
    return geoms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cdl", default="/tmp/frtopo/2022_30m_cdls.tif")
    parser.add_argument("--agtile", default="/tmp/drain/agtile/AgTile-US-TIFF/AgTile-US.tif")
    parser.add_argument("--counties", default="/tmp/frtopo/county/tl_2022_us_county.shp")
    parser.add_argument("--counties2021", default="/tmp/frtopo/county2021/cb_2021_us_county_20m.shp")
    parser.add_argument("--tile", type=int, default=TILE)
    args = parser.parse_args()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")

    wanted = set()
    with FRTOPO.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["fr_topo_status"] == "computed":
                wanted.add(row["fips"])

    cdl = rasterio.open(args.cdl)
    agtile = rasterio.open(args.agtile)
    geoms = load_geoms(Path(args.counties), wanted, cdl.crs)
    missing = wanted - set(geoms)
    if missing:
        geoms.update(load_geoms(Path(args.counties2021), missing, cdl.crs))
    missing = sorted(wanted - set(geoms))
    fips_list = sorted(geoms)
    index_of = {fips: i + 1 for i, fips in enumerate(fips_list)}
    crop_cells = {fips: 0 for fips in fips_list}
    tile_cells = {fips: 0 for fips in fips_list}

    for row0 in range(0, cdl.height, args.tile):
        for col0 in range(0, cdl.width, args.tile):
            win_h = min(args.tile, cdl.height - row0)
            win_w = min(args.tile, cdl.width - col0)
            window = Window(col0, row0, win_w, win_h)
            transform = cdl.window_transform(window)
            bounds = rasterio.windows.bounds(window, cdl.transform)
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
            crop = np.isin(cdl.read(1, window=window), list(CDL_CROP_CODES))
            if not crop.any():
                continue
            tile = np.zeros((win_h, win_w), dtype=np.uint8)
            reproject(
                source=rasterio.band(agtile, 1),
                destination=tile,
                src_transform=agtile.transform,
                src_crs=agtile.crs,
                dst_transform=transform,
                dst_crs=cdl.crs,
                resampling=Resampling.nearest,
                dst_nodata=0,
            )
            shapes = [(geoms[fips], index_of[fips]) for fips in hit]
            county = rasterize(
                shapes,
                out_shape=(win_h, win_w),
                transform=transform,
                fill=0,
                dtype="int32",
            )
            for fips in hit:
                mask = county == index_of[fips]
                if not mask.any():
                    continue
                crop_mask = mask & crop
                crop_cells[fips] += int(crop_mask.sum())
                tile_cells[fips] += int((crop_mask & (tile == 1)).sum())
        print(f"row {row0}", flush=True)

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "fips",
                "cdl_crop_cells",
                "agtile_crop_cells",
                "agtile_crop_fraction",
                "status",
                "source",
            ]
        )
        source = (
            "Valayamkunnath et al. 2020 AgTile-US, doi:10.1038/s41597-020-00596-x; "
            "share of 2022 CDL cultivated cells with AgTile value 1"
        )
        for fips in sorted(wanted):
            if fips not in crop_cells or crop_cells[fips] == 0:
                writer.writerow([fips, crop_cells.get(fips, 0), tile_cells.get(fips, 0), "", "not_computed", source])
                continue
            frac = tile_cells[fips] / crop_cells[fips]
            writer.writerow(
                [fips, crop_cells[fips], tile_cells[fips], f"{frac:.6f}", "computed", source]
            )
    print(f"wrote {OUT}; missing geometry {missing}")


if __name__ == "__main__":
    main()
