"""County share of CDL cultivated cells marked tile-drained by AgTile-US.

Corrected zonal count. scripts/compute_agtile_county_cropland_AN_v1.py and
data/us_county_agtile_cropland_AN_v1.csv are retained and are not used.
That first pass reprojected large windows and returned AgTile value 1 on
every cultivated cell. Direct reads of the same raster contain both 0 and 1.

AgTile-US: Valayamkunnath, Barlage, Chen, Gochis, and Franz. 2020.
Scientific Data 7:257. doi:10.1038/s41597-020-00596-x.
The opened TIFF is 30 m, binary, Albers with false northing 0.
The 2022 CDL is 30 m EPSG:5070. For the same longitude and latitude, the
two projected coordinates differ by 0 in x and by 1606786.260577336 m in y.
This script samples AgTile at the CDL cell centre after that shift, nearest
cell. It does not use the raster overviews.

Cropland codes match scripts/derive_fr_topo_us_AN_v1.py.
Connecticut uses the 2021 county file.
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
from rasterio.windows import Window, from_bounds
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

ROOT = Path(__file__).resolve().parents[1]
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v2.csv"
OUT = ROOT / "data" / "us_county_agtile_cropland_AN_v2.csv"
# CDL EPSG:5070 northing minus AgTile northing for the same lon/lat.
Y_SHIFT_M = 1606786.260577336
CDL_CROP_CODES = frozenset(
    list(range(1, 61))
    + [66, 67, 68, 69, 70, 71, 72, 74, 75, 76, 77]
    + list(range(204, 251))
    + [254]
)
TILE = 2048


def load_geoms(path: Path, wanted: set[str], dst_crs) -> dict[str, object]:
    reader = shapefile.Reader(str(path))
    fields = [field[0] for field in reader.fields[1:]]
    transformer = Transformer.from_crs(path.with_suffix(".prj").read_text(), dst_crs, always_xy=True)
    geoms = {}
    for record, shp in zip(reader.records(), reader.shapes()):
        attrs = dict(zip(fields, record))
        fips = str(attrs.get("GEOID") or "")
        if fips not in wanted:
            continue
        geom = shape(shp.__geo_interface__)
        geoms[fips] = shp_transform(transformer.transform, geom)
    return geoms


def sample_agtile(agtile, cdl_transform, win_h: int, win_w: int) -> np.ndarray:
    rows = np.arange(win_h)
    cols = np.arange(win_w)
    # Cell centres on the CDL window.
    xs = cdl_transform.c + (cols + 0.5) * cdl_transform.a
    ys = cdl_transform.f + (rows + 0.5) * cdl_transform.e
    x_ag = xs
    y_ag = ys - Y_SHIFT_M
    col_ag = np.floor((x_ag - agtile.transform.c) / agtile.transform.a).astype(np.int64)
    row_ag = np.floor((y_ag - agtile.transform.f) / agtile.transform.e).astype(np.int64)
    out = np.zeros((win_h, win_w), dtype=np.uint8)
    valid_cols = (col_ag >= 0) & (col_ag < agtile.width)
    if not valid_cols.any():
        return out
    row_min = int(row_ag.min())
    row_max = int(row_ag.max())
    col_min = int(col_ag[valid_cols].min())
    col_max = int(col_ag[valid_cols].max())
    if row_max < 0 or row_min >= agtile.height or col_max < 0 or col_min >= agtile.width:
        return out
    row_min_c = max(row_min, 0)
    row_max_c = min(row_max, agtile.height - 1)
    col_min_c = max(col_min, 0)
    col_max_c = min(col_max, agtile.width - 1)
    window = Window(col_min_c, row_min_c, col_max_c - col_min_c + 1, row_max_c - row_min_c + 1)
    block = agtile.read(1, window=window)
    rr = np.broadcast_to(row_ag[:, None], (win_h, win_w))
    cc = np.broadcast_to(col_ag[None, :], (win_h, win_w))
    inside = (
        (rr >= row_min_c)
        & (rr <= row_max_c)
        & (cc >= col_min_c)
        & (cc <= col_max_c)
    )
    sampled = np.zeros((win_h, win_w), dtype=np.uint8)
    sampled[inside] = block[rr[inside] - row_min_c, cc[inside] - col_min_c]
    return sampled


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
            tile = sample_agtile(agtile, transform, win_h, win_w)
            shapes = [(geoms[fips], index_of[fips]) for fips in hit]
            county = rasterize(shapes, out_shape=(win_h, win_w), transform=transform, fill=0, dtype="int32")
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
        writer.writerow(["fips", "cdl_crop_cells", "agtile_crop_cells", "agtile_crop_fraction", "status", "source"])
        source = (
            "Valayamkunnath et al. 2020 AgTile-US, doi:10.1038/s41597-020-00596-x; "
            "share of 2022 CDL cultivated cells with AgTile value 1; "
            "sampled after the constant northing shift to the CDL grid"
        )
        for fips in sorted(wanted):
            if fips not in crop_cells or crop_cells[fips] == 0:
                writer.writerow([fips, 0, 0, "", "not_computed", source])
                continue
            frac = tile_cells[fips] / crop_cells[fips]
            writer.writerow([fips, crop_cells[fips], tile_cells[fips], f"{frac:.6f}", "computed", source])
    print(f"wrote {OUT}; missing geometry {missing}")


if __name__ == "__main__":
    main()
