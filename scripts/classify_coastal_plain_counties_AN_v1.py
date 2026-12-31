"""Classify counties by the USGS Coastal Plain physiographic province.

Boundary: Fenneman and Johnson, Physiographic divisions of the conterminous
United States, USGS data release, doi:10.5066/P9B1S3K8. The opened shapefile
is physio_shp.zip from https://water.usgs.gov/GIS/dsdl/physio_shp.zip.
A county is Coastal Plain when at least half of its polygon area intersects
features whose PROVINCE is COASTAL PLAIN. The USGS purpose statement says the
primary use is regional and national data display rather than specific local
data analysis, because the coverage was automated from a 1:7,000,000-scale map.

County polygons: 2022 TIGER counties, and the 2021 cartographic file for
Connecticut, matching the FR_Topo county list.
Refuses to overwrite the output.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import shapefile
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shp_transform, unary_union
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
FRTOPO = ROOT / "data" / "us_county_frtopo_drainage_AN_v4.csv"
OUT = ROOT / "data" / "us_county_coastal_plain_AN_v1.csv"


def project(geom, transformer):
    return shp_transform(transformer.transform, geom)


def load_counties(path: Path, wanted: set[str], transformer) -> dict[str, object]:
    reader = shapefile.Reader(str(path))
    fields = [field[0] for field in reader.fields[1:]]
    geoms = {}
    for record, shp in zip(reader.records(), reader.shapes()):
        attrs = dict(zip(fields, record))
        fips = str(attrs.get("GEOID") or "")
        if fips in wanted:
            geoms[fips] = project(shape(shp.__geo_interface__), transformer)
    return geoms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--physio", default="/tmp/physio/physio.shp")
    parser.add_argument("--counties", default="/tmp/frtopo/county/tl_2022_us_county.shp")
    parser.add_argument("--counties2021", default="/tmp/frtopo/county2021/cb_2021_us_county_20m.shp")
    args = parser.parse_args()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")

    wanted = set()
    meta = {}
    with FRTOPO.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            wanted.add(row["fips"])
            meta[row["fips"]] = row

    # Equal-area projection for area shares. EPSG:5070.
    to_albers = Transformer.from_crs("EPSG:4269", "EPSG:5070", always_xy=True)
    reader = shapefile.Reader(args.physio)
    fields = [field[0] for field in reader.fields[1:]]
    coastal = []
    sections = []
    for record, shp in zip(reader.records(), reader.shapes()):
        attrs = dict(zip(fields, record))
        if attrs.get("PROVINCE") != "COASTAL PLAIN":
            continue
        geom = project(shape(shp.__geo_interface__), to_albers)
        if not geom.is_valid:
            geom = geom.buffer(0)
        coastal.append(geom)
        sections.append(attrs.get("SECTION") or "")
    tree = STRtree(coastal)

    counties = load_counties(Path(args.counties), wanted, to_albers)
    missing = wanted - set(counties)
    if missing:
        counties.update(load_counties(Path(args.counties2021), missing, to_albers))

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "fips",
                "state",
                "county",
                "coastal_plain_area_share",
                "coastal_plain",
                "sections",
                "status",
                "source",
            ]
        )
        source = (
            "USGS Physiographic divisions of the conterminous U.S., "
            "doi:10.5066/P9B1S3K8; PROVINCE=COASTAL PLAIN; majority area"
        )
        for fips in sorted(wanted):
            row = meta[fips]
            geom = counties.get(fips)
            if geom is None or geom.is_empty or geom.area <= 0:
                writer.writerow([fips, row["state"], row["county"], "", "", "", "no_geometry", source])
                continue
            if not geom.is_valid:
                geom = geom.buffer(0)
            hits = tree.query(geom)
            pieces = []
            hit_sections = set()
            for idx in hits:
                inter = geom.intersection(coastal[int(idx)])
                if not inter.is_empty:
                    pieces.append(inter)
                    hit_sections.add(sections[int(idx)])
            share = 0.0
            if pieces:
                share = unary_union(pieces).area / geom.area
            flag = "yes" if share >= 0.5 else "no"
            writer.writerow(
                [
                    fips,
                    row["state"],
                    row["county"],
                    f"{share:.6f}",
                    flag,
                    ";".join(sorted(hit_sections)),
                    "classified",
                    source,
                ]
            )
    print(f"wrote {OUT}; counties {len(wanted)}; missing geometry {sorted(wanted - set(counties))}")


if __name__ == "__main__":
    main()
