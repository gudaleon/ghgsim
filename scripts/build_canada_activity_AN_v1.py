"""Build provincial livestock and crop activity files from Statistics Canada.

Reads the public CSV zips. A blank VALUE stays blank. STATUS and SYMBOL are
kept. No gap is filled. Years kept are 1990-2024, the span of the opened
NIR provincial agriculture workbooks, plus census years that fall in that span.

Download cache defaults to /tmp/ghgsim_src. Outputs are new AN_v1 files.
"""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ghgsim_src")
OUT = ROOT / "data"

PROVINCES = (
    "Newfoundland and Labrador",
    "Prince Edward Island",
    "Nova Scotia",
    "New Brunswick",
    "Quebec",
    "Ontario",
    "Manitoba",
    "Saskatchewan",
    "Alberta",
    "British Columbia",
)
YEAR_MIN = 1990
YEAR_MAX = 2024

TABLES = {
    "32100130": {
        "table_id": "32-10-0130-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210013001",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100130-eng.zip",
        "kind": "semi_cattle",
    },
    "32100129": {
        "table_id": "32-10-0129-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210012901",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100129-eng.zip",
        "kind": "semi_sheep",
    },
    "32100160": {
        "table_id": "32-10-0160-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210016001",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100160-eng.zip",
        "kind": "semi_hogs",
    },
    "32100359": {
        "table_id": "32-10-0359-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210035901",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100359-eng.zip",
        "kind": "crops_annual",
    },
    "32100424": {
        "table_id": "32-10-0424-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210042401",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100424-eng.zip",
        "kind": "census",
        "class_col": "Cattle and calves",
    },
    "32100370": {
        "table_id": "32-10-0370-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210037001",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100370-eng.zip",
        "kind": "census",
        "class_col": "Cattle",
    },
    "32100425": {
        "table_id": "32-10-0425-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210042501",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100425-eng.zip",
        "kind": "census",
        "class_col": "Sheep and lambs",
    },
    "32100371": {
        "table_id": "32-10-0371-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210037101",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100371-eng.zip",
        "kind": "census",
        "class_col": "Sheep",
    },
    "32100426": {
        "table_id": "32-10-0426-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210042601",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100426-eng.zip",
        "kind": "census",
        "class_col": "Pigs",
    },
    "32100372": {
        "table_id": "32-10-0372-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210037201",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100372-eng.zip",
        "kind": "census",
        "class_col": "Pigs",
    },
    "32100428": {
        "table_id": "32-10-0428-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210042801",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100428-eng.zip",
        "kind": "census",
        "class_col": "Poultry inventory",
    },
    "32100374": {
        "table_id": "32-10-0374-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210037401",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100374-eng.zip",
        "kind": "census",
        "class_col": "Poultry inventory",
    },
    "32100416": {
        "table_id": "32-10-0416-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210041601",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100416-eng.zip",
        "kind": "census_crop",
        "class_col": "Hay and field crops",
    },
    "32100309": {
        "table_id": "32-10-0309-01",
        "url": "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210030901",
        "zip": "https://www150.statcan.gc.ca/n1/tbl/csv/32100309-eng.zip",
        "kind": "census_crop",
        "class_col": "Field crops and hay",
    },
}

CROP_KEEP = {
    ("Seeded area (hectares)", "Hectares"),
    ("Harvested area (hectares)", "Hectares"),
    ("Average yield (kilograms per hectare)", "Kilograms per hectare"),
    ("Production (metric tonnes)", "Metric tonnes"),
}


def _zip_path(pid: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{pid}.zip"
    if path.exists() and path.stat().st_size > 0:
        return path
    url = TABLES[pid]["zip"]
    with urlopen(url, timeout=120) as response:
        path.write_bytes(response.read())
    return path


def _cube_vintage(zf: zipfile.ZipFile) -> str:
    meta = [name for name in zf.namelist() if name.endswith("_MetaData.csv")][0]
    lines = zf.read(meta).decode("utf-8-sig").splitlines()
    row = next(csv.reader([lines[1]]))
    # Cube header: title, product, cansim, url, notes, archive, frequency, start, end
    start = row[7] if len(row) > 7 else ""
    end = row[8] if len(row) > 8 else ""
    status = row[5] if len(row) > 5 else ""
    freq = row[6] if len(row) > 6 else ""
    return f"cube reference period {start} to {end}; {freq}; {status}; downloaded 2026-12-31"


def _rows(pid: str) -> tuple[list[dict[str, str]], str]:
    zf = zipfile.ZipFile(_zip_path(pid))
    vintage = _cube_vintage(zf)
    name = [item for item in zf.namelist() if item.endswith(".csv") and "Meta" not in item][0]
    text = zf.read(name).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text))), vintage


def _year(ref: str) -> int | None:
    if not ref:
        return None
    try:
        return int(ref[:4])
    except ValueError:
        return None


def _province_from_census_geo(geo: str) -> str | None:
    for province in PROVINCES:
        if geo == province or geo.startswith(province + " ["):
            # Census province rows carry a PR code. Sub-provincial names can
            # start with the province name only inside the bracket, which this
            # prefix test does not match.
            if "[PR" in geo or geo == province:
                return province
    return None


def _head(value: str, scalar: str) -> str:
    if value.strip() == "":
        return ""
    if scalar.strip() == "thousands":
        return str(float(value) * 1000.0)
    if scalar.strip() in {"units", "units "}:
        return value.strip()
    return ""


def _write(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build() -> None:
    livestock: list[dict[str, str]] = []
    crops: list[dict[str, str]] = []
    provenance: list[dict[str, str]] = []

    livestock_fields = [
        "province",
        "year",
        "survey_or_census",
        "animal_class",
        "farm_type",
        "unit_of_measure_member",
        "value_published",
        "scalar_factor",
        "uom",
        "value_head",
        "status",
        "symbol",
        "table_id",
        "url",
        "vintage",
        "units",
    ]
    crop_fields = [
        "province",
        "year",
        "survey_or_census",
        "crop",
        "measure",
        "unit_of_measure_member",
        "value_published",
        "scalar_factor",
        "uom",
        "status",
        "symbol",
        "table_id",
        "url",
        "vintage",
        "units",
    ]

    for pid, spec in TABLES.items():
        rows, vintage = _rows(pid)
        kind = spec["kind"]
        kept = 0
        blank = 0
        for row in rows:
            year = _year(row.get("REF_DATE", ""))
            if year is None or year < YEAR_MIN or year > YEAR_MAX:
                continue
            if kind.startswith("semi"):
                province = row.get("GEO", "")
                if province not in PROVINCES:
                    continue
                value = row.get("VALUE", "")
                if value.strip() == "":
                    blank += 1
                livestock.append(
                    {
                        "province": province,
                        "year": str(year),
                        "survey_or_census": row.get("Survey date", ""),
                        "animal_class": row.get("Livestock", ""),
                        "farm_type": row.get("Farm type", ""),
                        "unit_of_measure_member": "",
                        "value_published": value,
                        "scalar_factor": row.get("SCALAR_FACTOR", ""),
                        "uom": row.get("UOM", ""),
                        "value_head": _head(value, row.get("SCALAR_FACTOR", "")),
                        "status": row.get("STATUS", ""),
                        "symbol": row.get("SYMBOL", ""),
                        "table_id": spec["table_id"],
                        "url": spec["url"],
                        "vintage": vintage,
                        "units": "Head; published scalar_factor applies to value_published. value_head multiplies by 1000 only when scalar_factor is thousands.",
                    }
                )
                kept += 1
            elif kind == "census":
                province = _province_from_census_geo(row.get("GEO", ""))
                if province is None:
                    continue
                # Keep the Number unit. Census tables also publish farm counts.
                unit_member = row.get("Unit of measure", "")
                if unit_member and unit_member != "Number":
                    continue
                value = row.get("VALUE", "")
                if value.strip() == "":
                    blank += 1
                livestock.append(
                    {
                        "province": province,
                        "year": str(year),
                        "survey_or_census": "Census of Agriculture",
                        "animal_class": row.get(spec["class_col"], ""),
                        "farm_type": "",
                        "unit_of_measure_member": unit_member,
                        "value_published": value,
                        "scalar_factor": row.get("SCALAR_FACTOR", ""),
                        "uom": row.get("UOM", ""),
                        "value_head": _head(value, row.get("SCALAR_FACTOR", "")),
                        "status": row.get("STATUS", ""),
                        "symbol": row.get("SYMBOL", ""),
                        "table_id": spec["table_id"],
                        "url": spec["url"],
                        "vintage": vintage,
                        "units": "Number of animals as published. Census scalar_factor is units.",
                    }
                )
                kept += 1
            elif kind == "crops_annual":
                province = row.get("GEO", "")
                if province not in PROVINCES:
                    continue
                measure = row.get("Harvest disposition", "")
                uom = row.get("UOM", "")
                if (measure, uom) not in CROP_KEEP:
                    continue
                value = row.get("VALUE", "")
                if value.strip() == "":
                    blank += 1
                crops.append(
                    {
                        "province": province,
                        "year": str(year),
                        "survey_or_census": "annual field crop estimate",
                        "crop": row.get("Type of crop", ""),
                        "measure": measure,
                        "unit_of_measure_member": "",
                        "value_published": value,
                        "scalar_factor": row.get("SCALAR_FACTOR", ""),
                        "uom": uom,
                        "status": row.get("STATUS", ""),
                        "symbol": row.get("SYMBOL", ""),
                        "table_id": spec["table_id"],
                        "url": spec["url"],
                        "vintage": vintage,
                        "units": f"{uom}; scalar_factor {row.get('SCALAR_FACTOR', '')} as published. Value is not rescaled.",
                    }
                )
                kept += 1
            elif kind == "census_crop":
                province = _province_from_census_geo(row.get("GEO", ""))
                if province is None:
                    continue
                unit_member = row.get("Unit of measure", "")
                if unit_member not in {"Hectares", "Acres", "Number"}:
                    continue
                # Keep hectares and farm counts. Acres are the published imperial companion.
                value = row.get("VALUE", "")
                if value.strip() == "":
                    blank += 1
                crops.append(
                    {
                        "province": province,
                        "year": str(year),
                        "survey_or_census": "Census of Agriculture",
                        "crop": row.get(spec["class_col"], ""),
                        "measure": unit_member,
                        "unit_of_measure_member": unit_member,
                        "value_published": value,
                        "scalar_factor": row.get("SCALAR_FACTOR", ""),
                        "uom": row.get("UOM", ""),
                        "status": row.get("STATUS", ""),
                        "symbol": row.get("SYMBOL", ""),
                        "table_id": spec["table_id"],
                        "url": spec["url"],
                        "vintage": vintage,
                        "units": f"{row.get('UOM', '')}; scalar_factor as published. Value is not rescaled.",
                    }
                )
                kept += 1
        provenance.append(
            {
                "table_id": spec["table_id"],
                "product_id": pid,
                "url": spec["url"],
                "csv_zip": spec["zip"],
                "vintage": vintage,
                "rows_kept": str(kept),
                "blank_value_rows_kept": str(blank),
                "years_kept": f"{YEAR_MIN}-{YEAR_MAX}",
                "geography": "10 provinces; territories and Canada totals excluded",
                "gap_rule": "Blank VALUE left blank. STATUS and SYMBOL retained. No imputation.",
            }
        )

    _write(OUT / "canada_provincial_livestock_activity_AN_v1.csv", livestock_fields, livestock)
    _write(OUT / "canada_provincial_crop_activity_AN_v1.csv", crop_fields, crops)
    _write(
        OUT / "canada_activity_provenance_AN_v1.csv",
        [
            "table_id",
            "product_id",
            "url",
            "csv_zip",
            "vintage",
            "rows_kept",
            "blank_value_rows_kept",
            "years_kept",
            "geography",
            "gap_rule",
        ],
        provenance,
    )
    gaps = [
        {
            "gap": "hog inventory before 2008",
            "detail": "Table 32-10-0160-01 cube reference period starts 2008-01-01. Inactive table 32-10-0145-01 is the predecessor. Its CSV zip returned an empty file on 2026-12-31, and the open.canada.ca resource download was rejected. Years 1990-2007 are not filled.",
        },
        {
            "gap": "poultry inventory outside census years",
            "detail": "Provincial poultry inventories opened here are Census tables 32-10-0428-01 (2011 and 2016) and 32-10-0374-01 (2021). Table 32-10-0318-01 covers 1916-1982 and does not cover 1990-2024. No annual provincial poultry inventory for the NIR years was opened. Intercensal years are not filled.",
        },
        {
            "gap": "census livestock and crops outside 2011, 2016, 2021",
            "detail": "Census tables opened here are 2011, 2016, and 2021. Earlier census years were not opened and are not filled. Semi-annual cattle and sheep cover 1990-2024.",
        },
        {
            "gap": "suppressed and blank cells",
            "detail": "Rows with blank VALUE are kept with STATUS and SYMBOL. They are gaps.",
        },
        {
            "gap": "territories",
            "detail": "Yukon, Northwest Territories, and Nunavut are outside the 10-province request and are not in these files.",
        },
    ]
    _write(OUT / "canada_activity_gaps_AN_v1.csv", ["gap", "detail"], gaps)
    print(f"livestock rows {len(livestock)} crop rows {len(crops)}")


if __name__ == "__main__":
    build()
