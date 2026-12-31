"""Derive US county FR_Topo covariates. Does not invent FR_Topo.

Published method, opened for this script:
- Rochette et al. 2008, Can. J. Soil Sci. 88:641-654, companion inventory
  paper: Ftopo = Pwet * Pcult. Category 1 landforms use depressions plus
  half of lower slopes. Category 2 landforms use depressions only.
  A missing-landform default of 5% is stated for a few Canadian ecodistricts.
- Liang et al. 2020, Nutr. Cycl. Agroecosyst. 117:145-167,
  DOI 10.1007/s10705-020-10058-w: FR_Topo is the fraction of lowland soil.
  Lowland soils are described as imperfectly and poorly drained, with mottles,
  in concave lower landscape positions. The dry-region EF uses that fraction.
- MacMillan and Pettapiece 2000, AAFC Technical Bulletin 2000-2E, is the DEM
  landform segmentation cited by both papers. The opened bulletin describes a
  fuzzy 15-facet model. This script does not replace that model with invented
  slope or wetness thresholds.

Outputs leave fr_topo blank. Drainage-class area fractions, hydric-rating
area fractions, DEM slope, and CDL cropland fraction are covariates only.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from pyproj import Transformer
from rasterio.mask import mask
from shapely.geometry import mapping, shape
from shapely.ops import transform, unary_union

# Crop and double-crop codes from the NASS CDL legend opened 2026-12-31.
# Grass/pasture is code 176 and is not in this set. Fallow is code 61.
CDL_CROP_CODES = frozenset(
    list(range(1, 61))
    + [66, 67, 68, 69, 70, 71, 72, 74, 75, 76, 77]
    + [
        204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217,
        218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231,
        232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245,
        246, 247, 248, 249, 250, 254,
    ]
)

ROOT = Path(__file__).resolve().parents[1]
GAP = ROOT / "data" / "us_dry_county_frtopo_gap_AN_v1.csv"
SDA = "https://sdmdataaccess.sc.egov.usda.gov/Tabular/post.rest"
REASON = (
    "FR_Topo not assigned. Rochette Pwet needs MacMillan landform segments and "
    "a Category 1 or Category 2 landform class. Liang lowland fraction needs "
    "imperfect or poor drainage, mottles, and concave lower positions. "
    "No published mapping from SSURGO drainage class, hydrologic group, or "
    "topographic wetness index to FR_Topo was applied."
)


def sda(query: str) -> list[list[str]]:
    body = urllib.parse.urlencode({"query": query, "format": "JSON"}).encode()
    req = urllib.request.Request(SDA, data=body, headers={"User-Agent": "ghgsim-research"})
    with urllib.request.urlopen(req, timeout=180) as response:
        payload = json.loads(response.read().decode())
    return payload.get("Table") or []


def load_counties(path: Path) -> dict[str, object]:
    reader = shapefile.Reader(str(path))
    fields = [field[0] for field in reader.fields[1:]]
    out = {}
    for item in reader.iterShapeRecords():
        record = dict(zip(fields, item.record, strict=True))
        geoid = str(record.get("GEOID") or "")
        if geoid:
            out[geoid] = shape(item.shape.__geo_interface__)
    return out


def project_geom(geom, transformer: Transformer):
    return transform(transformer.transform, geom)


def county_transformer(geom) -> Transformer:
    lon = geom.centroid.x
    lat = geom.centroid.y
    zone = int((lon + 180) // 6) + 1
    epsg = 32600 + zone if lat >= 0 else 32700 + zone
    return Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)


def drainage_covariates(county_geom) -> dict[str, str]:
    """Area-weighted SSURGO drainage and hydric fractions inside the county."""
    minx, miny, maxx, maxy = county_geom.bounds
    wkt = (
        f"POLYGON(({minx} {miny}, {maxx} {miny}, {maxx} {maxy}, "
        f"{minx} {maxy}, {minx} {miny}))"
    )
    mukeys = [row[0] for row in sda(
        "SELECT mukey FROM SDA_Get_Mukey_from_intersection_with_WktWgs84("
        f"'{wkt}')"
    )]
    if not mukeys:
        return {"ssurgo_status": "no map units returned", "ssurgo_area_m2": ""}

    transformer = county_transformer(county_geom)
    county_m = project_geom(county_geom, transformer)
    drainage_area: dict[str, float] = {}
    hydgrp_area: dict[str, float] = {}
    hydric_yes = 0.0
    covered = 0.0
    # Component percent is the within-map-unit share. Intersection area is
    # split by that share. A missing drainage class or hydrologic group is
    # kept as its own label. Neither fraction is FR_Topo.
    # One map unit per geometry request. A 40-key WKT response returned HTTP 413.
    print(f"ssurgo map units {len(mukeys)}", flush=True)
    for start in range(0, len(mukeys), 1):
        chunk = mukeys[start:start + 1]
        key_list = ",".join(chunk)
        if start == 0 or (start + 1) % 50 == 0 or start + 1 == len(mukeys):
            print(f"ssurgo geometry {start + 1}/{len(mukeys)}", flush=True)
        polygons = sda(
            "SELECT mukey, mupolygongeo.STAsText() FROM mupolygon "
            f"WHERE mukey IN ({key_list})"
        )
        components = sda(
            "SELECT mukey, drainagecl, hydricrating, hydgrp, comppct_r FROM component "
            f"WHERE mukey IN ({key_list})"
        )
        by_mukey: dict[str, list[tuple[str, str, str, float]]] = {}
        for mukey, drainage, hydric, hydgrp, pct in components:
            try:
                share = float(pct) / 100.0
            except (TypeError, ValueError):
                continue
            by_mukey.setdefault(str(mukey), []).append(
                (drainage or "missing", hydric or "missing", hydgrp or "missing", share)
            )
        geoms: dict[str, list] = {}
        for mukey, wkt_text in polygons:
            if not wkt_text:
                continue
            geoms.setdefault(str(mukey), []).append(shape(_wkt_to_geojson(wkt_text)))
        for mukey, parts in geoms.items():
            merged = unary_union(parts)
            clipped = merged.intersection(county_geom)
            if clipped.is_empty:
                continue
            area = project_geom(clipped, transformer).area
            covered += area
            shares = by_mukey.get(mukey) or [("missing", "missing", "missing", 1.0)]
            share_sum = sum(item[3] for item in shares) or 1.0
            for drainage, hydric, hydgrp, share in shares:
                part = area * (share / share_sum)
                drainage_area[drainage] = drainage_area.get(drainage, 0.0) + part
                hydgrp_area[hydgrp] = hydgrp_area.get(hydgrp, 0.0) + part
                if hydric == "Yes":
                    hydric_yes += part
    county_area = county_m.area
    result = {
        "ssurgo_status": "area-weighted covariates; not FR_Topo",
        "ssurgo_area_m2": f"{covered:.1f}",
        "county_area_m2": f"{county_area:.1f}",
        "hydric_yes_fraction": f"{(hydric_yes / covered):.6f}" if covered else "",
    }
    for name, area in sorted(drainage_area.items()):
        key = "drain_" + name.lower().replace(" ", "_").replace("/", "_")
        result[key] = f"{(area / covered):.6f}" if covered else ""
    for name, area in sorted(hydgrp_area.items()):
        key = "hydgrp_" + name.lower().replace(" ", "_").replace("/", "_")
        result[key] = f"{(area / covered):.6f}" if covered else ""
    return result


def _wkt_to_geojson(wkt_text: str):
    from shapely import wkt as shapely_wkt

    return shapely_wkt.loads(wkt_text).__geo_interface__


def dem_covariates(county_geom, dem_path: Path) -> dict[str, str]:
    with rasterio.open(dem_path) as src:
        try:
            data, transform_affine = mask(src, [mapping(county_geom)], crop=True, filled=False)
        except ValueError:
            return {"dem_status": "county does not overlap this DEM tile"}
        band = data[0]
        valid = ~band.mask if np.ma.isMaskedArray(band) else np.isfinite(band)
        elev = np.array(band.filled(np.nan) if np.ma.isMaskedArray(band) else band, dtype=float)
        if valid.sum() < 9:
            return {"dem_status": "too few DEM cells inside the county"}
        # Slope in degrees from the DEM cell spacing. This is a covariate.
        # It is not a MacMillan landform class and it is not FR_Topo.
        lat = county_geom.centroid.y
        dy = abs(transform_affine.e) * 111_320.0
        dx = abs(transform_affine.a) * 111_320.0 * max(np.cos(np.deg2rad(lat)), 0.01)
        filled = np.where(valid, elev, np.nan)
        gy, gx = np.gradient(filled, dy, dx)
        slope = np.degrees(np.arctan(np.hypot(gx, gy)))
        slope_valid = slope[np.isfinite(slope)]
        return {
            "dem_status": "slope covariate computed; not FR_Topo",
            "dem_cells": str(int(valid.sum())),
            "dem_mean_slope_deg": f"{float(np.mean(slope_valid)):.4f}" if slope_valid.size else "",
        }


def cdl_covariates(county_geom, cdl_path: Path) -> dict[str, str]:
    with rasterio.open(cdl_path) as src:
        transformer = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True)
        projected = project_geom(county_geom, transformer)
        try:
            data, _ = mask(src, [mapping(projected)], crop=True, filled=False)
        except ValueError:
            return {"cdl_status": "county does not overlap this CDL raster"}
        band = data[0]
        valid = ~band.mask if np.ma.isMaskedArray(band) else np.ones(band.shape, dtype=bool)
        values = np.array(band.filled(0) if np.ma.isMaskedArray(band) else band)
        n = int(valid.sum())
        if n == 0:
            return {"cdl_status": "no CDL cells inside the county"}
        # Crop codes are the NASS CDL legend classes listed in CDL_CROP_CODES.
        # Class 61 is fallow/idle cropland and is reported separately.
        # Class 176 is grass/pasture and is not counted as cropland.
        # This share is a county covariate. It is not FR_Topo.
        cultivated = valid & np.isin(values, list(CDL_CROP_CODES))
        fallow = valid & (values == 61)
        return {
            "cdl_status": "cropland fraction covariate; not FR_Topo",
            "cdl_cells": str(n),
            "cdl_crop_legend_fraction": f"{float(cultivated.sum()) / n:.6f}",
            "cdl_fallow_class_61_fraction": f"{float(fallow.sum()) / n:.6f}",
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--counties", required=True, help="Census county shapefile")
    parser.add_argument("--fips", nargs="+", required=True)
    parser.add_argument("--dem", default="", help="Optional DEM GeoTIFF")
    parser.add_argument("--cdl", default="", help="Optional CDL GeoTIFF")
    parser.add_argument(
        "--out",
        default=str(ROOT / "data" / "us_county_frtopo_AN_v1.csv"),
    )
    args = parser.parse_args()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")

    dry = {}
    with GAP.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            dry[row["fips"]] = row
    counties = load_counties(Path(args.counties))

    rows = []
    extra_keys: list[str] = []
    for fips in args.fips:
        if fips not in dry:
            raise SystemExit(f"{fips} is not in {GAP.name}")
        if dry[fips]["dry_hargreaves"] != "yes":
            raise SystemExit(f"{fips} is not a dry county in {GAP.name}")
        geom = counties.get(fips)
        if geom is None:
            raise SystemExit(f"{fips} missing from county shapefile")
        row = {
            "fips": fips,
            "state": dry[fips]["state"],
            "county": dry[fips]["county"],
            "p_over_pe_hargreaves": dry[fips]["p_over_pe_hargreaves"],
            "fr_topo": "",
            "fr_topo_status": "not_assigned",
            "reason": REASON,
        }
        print(f"county {fips}", flush=True)
        row.update(drainage_covariates(geom))
        if args.dem:
            row.update(dem_covariates(geom, Path(args.dem)))
        if args.cdl:
            row.update(cdl_covariates(geom, Path(args.cdl)))
        for key in row:
            if key not in extra_keys:
                extra_keys.append(key)
        rows.append(row)

    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=extra_keys)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out} rows {len(rows)} fr_topo assigned 0")


if __name__ == "__main__":
    main()
