"""Record FR_Topo sources that were opened, and leave unsourced values blank.

Canadian ecodistrict Ftopo is copied from the public Holos CSV. Holos divides
that column by 100. Provincial Pwet is computed from Soil Landscapes of Canada
v3.2 using the landform rules in Rochette et al. 2008. Pwet is not FR_Topo:
Rochette defines Ftopo = Pwet x Pcult, and Pcult was not recomputed.

US county FR_Topo is left blank. Rochette 2008 and Liang et al. 2020 do not
publish US county values.
"""

from __future__ import annotations

import csv
import struct
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/ghgsim_src")
OUT = ROOT / "data"

PROVINCE_NAME = {
    "NL": "Newfoundland and Labrador",
    "PE": "Prince Edward Island",
    "NS": "Nova Scotia",
    "NB": "New Brunswick",
    "QC": "Quebec",
    "ON": "Ontario",
    "MB": "Manitoba",
    "SK": "Saskatchewan",
    "AB": "Alberta",
    "BC": "British Columbia",
}

# Rochette et al. 2008, Can. J. Soil Sci. 88:641-654, text of the Ftopo paragraph.
# Category 1: depressions plus half of lower slopes. Category 2: depressions only.
# Steep is Table 1 of Rochette et al. 2008 paper II: positions "None", mean Pwet 0.0.
# Inclined is Category 2 in the paragraph (depressions). Table 1 lists Inclined
# dissected as None, mean 0.0. This build follows the paragraph and records the
# Table 1 conflict. It does not replace the result with 0.
CATEGORY_1 = {"H", "R"}
CATEGORY_2 = {"U", "L", "M", "I", "T"}
STEEP = {"S"}


def _dbf_records(data: bytes) -> list[dict[str, str]]:
    nrec = struct.unpack("<I", data[4:8])[0]
    hlen = struct.unpack("<H", data[8:10])[0]
    rlen = struct.unpack("<H", data[10:12])[0]
    fields: list[tuple[str, int]] = []
    offset = 32
    while data[offset] != 0x0D:
        name = data[offset : offset + 11].split(b"\x00", 1)[0].decode("ascii")
        length = data[offset + 16]
        fields.append((name, length))
        offset += 32
    rows = []
    for index in range(nrec):
        record = data[hlen + index * rlen : hlen + (index + 1) * rlen]
        if not record or record[0:1] == b"*":
            continue
        position = 1
        row = {}
        for name, length in fields:
            row[name] = record[position : position + length].decode("latin1").strip()
            position += length
        rows.append(row)
    return rows


def _write(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build() -> None:
    holos_src = CACHE / "holos" / "ecodistrict_to_ecozone_mapping.csv"
    holos_rows = []
    with holos_src.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            published = row["Ftopo"]
            fraction = "" if published.strip() == "" else str(float(published) / 100.0)
            holos_rows.append(
                {
                    "ecodistrict": row["Ecodistrict"],
                    "ecozone": row["Ecozone"],
                    "province": row["Province"],
                    "ftopo_published": published,
                    "ftopo_unit_in_file": "percent; Holos EcodistrictDefaultsData.cs comment says percentage, and GetFractionOfLandOccupiedByPortionsOfLandscape divides by 100",
                    "fr_topo_fraction": fraction,
                    "source_file": "H.Content/Resources/ecodistrict_to_ecozone_mapping.csv",
                    "holos_commit": "16c0fa7146b39ef1ff0d063c8049b13ae28b1093",
                    "source_url": "https://github.com/holos-aafc/Holos/blob/16c0fa7146b39ef1ff0d063c8049b13ae28b1093/H.Content/Resources/ecodistrict_to_ecozone_mapping.csv",
                    "citation_note": "Holos V4 algorithm documentation p. 70 defines FR_Topo as the fraction of land occupied by lower portions of the landscape from Rochette et al. 2008. The CSV does not itself cite the paper or state how each ecodistrict value was computed.",
                }
            )
    _write(
        OUT / "canada_ecodistrict_ftopo_holos_AN_v1.csv",
        [
            "ecodistrict",
            "ecozone",
            "province",
            "ftopo_published",
            "ftopo_unit_in_file",
            "fr_topo_fraction",
            "source_file",
            "holos_commit",
            "source_url",
            "citation_note",
        ],
        holos_rows,
    )

    slc = zipfile.ZipFile(CACHE / "slc.zip")
    lst = _dbf_records(slc.read("ca_all_slc_v3r2_lst.dbf"))
    lat = _dbf_records(slc.read("ca_all_slc_v3r2_lat.dbf"))
    land_area = {row["POLY_ID"]: float(row["LAND_AREA"]) for row in lat if row["LAND_AREA"]}

    # Component wet share of the component's own area.
    wet_area = defaultdict(float)
    known_area = defaultdict(float)
    missing_area = defaultdict(float)
    steep_area = defaultdict(float)
    inclined_area = defaultdict(float)
    for row in lst:
        province = row["PROVINCE"]
        if province not in PROVINCE_NAME:
            continue
        poly = row["POLY_ID"]
        if poly not in land_area or row["PERCENT"] == "":
            continue
        area = land_area[poly] * float(row["PERCENT"]) / 100.0
        lf_type = row["LF_TYPE"]
        segment = row["LF_SEGMENT"]
        if lf_type in STEEP:
            steep_area[province] += area
            known_area[province] += area
            continue
        if lf_type not in CATEGORY_1 and lf_type not in CATEGORY_2:
            missing_area[province] += area
            continue
        known_area[province] += area
        if lf_type == "I":
            inclined_area[province] += area
        if lf_type in CATEGORY_1 and segment == "D":
            wet_area[province] += area
        elif lf_type in CATEGORY_1 and segment == "L":
            wet_area[province] += 0.5 * area
        elif lf_type in CATEGORY_2 and segment == "D":
            wet_area[province] += area

    pwet_rows = []
    for code, name in PROVINCE_NAME.items():
        denom = known_area[code]
        pwet = "" if denom == 0 else str(wet_area[code] / denom)
        pwet_rows.append(
            {
                "province_code": code,
                "province": name,
                "pwet": pwet,
                "pwet_definition": "land-area-weighted share of SLC v3.2 landscape-segment area in Rochette wet positions; not multiplied by Pcult",
                "area_with_landform": str(denom),
                "area_missing_landform": str(missing_area[code]),
                "area_steep_pwet_zero": str(steep_area[code]),
                "area_inclined": str(inclined_area[code]),
                "fr_topo": "",
                "fr_topo_status": "gap: Rochette Ftopo = Pwet x Pcult; Pcult was not recomputed from Census crop areas",
                "slc_source": "https://sis.agr.gc.ca/nsdb/ca/cac003/cac003.20110308.v3.2/ca_all_slc_v3r2.zip",
                "slc_citation": "Soil Landscapes of Canada Working Group, 2011. Soil Landscapes of Canada version 3.2. Agriculture and Agri-Food Canada.",
                "landform_codes": "https://sis.agr.gc.ca/cansis/nsdb/slc/v3.2/ldt/lf_type.html and lf_segment.html",
                "rochette_rule": "Rochette et al. 2008 Can. J. Soil Sci. 88:641-654: Category 1 Hummocky and Ridged, Pwet = depressions + half lower slopes; Category 2 Undulating, Level, Rolling, Inclined, Terraced, Pwet = depressions. Knob and Kettle is named by Rochette and is not a separate SLC v3.2 LF_TYPE code.",
            }
        )
    _write(
        OUT / "canada_provincial_pwet_slc_AN_v1.csv",
        list(pwet_rows[0].keys()),
        pwet_rows,
    )

    dry_rows = []
    with (OUT / "county_p_pe_may_oct_AN_v2.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            ratio = row.get("p_over_pe_hargreaves", "")
            if ratio == "" or float(ratio) >= 1.0:
                continue
            dry_rows.append(
                {
                    "fips": row["fips"],
                    "state": row["state"],
                    "county": row["county"],
                    "p_over_pe_hargreaves": ratio,
                    "fr_topo": "",
                    "status": "gap",
                    "reason": "Rochette et al. 2008 and Liang et al. 2020 do not publish US county FR_Topo. No US value was estimated.",
                }
            )
    _write(
        OUT / "us_dry_county_frtopo_gap_AN_v1.csv",
        ["fips", "state", "county", "p_over_pe_hargreaves", "fr_topo", "status", "reason"],
        dry_rows,
    )
    print(f"holos ecodistrict rows {len(holos_rows)} dry counties {len(dry_rows)}")


if __name__ == "__main__":
    build()
