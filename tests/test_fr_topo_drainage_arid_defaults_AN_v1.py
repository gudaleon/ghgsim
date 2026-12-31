"""Checks for the artificial-drainage FR_Topo, arid diagnosis, and 2019 default path."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_nass_national_tile_acres_match_the_opened_census_file():
    path = ROOT / "data" / "us_nass_drainage_national_AN_v1.csv"
    rows = {(row["year"], row["item"]): row for row in csv.DictReader(path.open(encoding="utf-8"))}
    assert rows[("2022", "tile_acres")]["acres"] == "53181605"
    assert rows[("2022", "ditch_acres")]["acres"] == "42894717"
    assert rows[("2017", "tile_acres")]["acres"] == "55604663"


def test_iowa_disclosed_tile_acres_sum_to_the_published_state_total():
    path = ROOT / "data" / "us_county_nass_drainage_AN_v1.csv"
    rows = [row for row in csv.DictReader(path.open(encoding="utf-8")) if row["state"] == "IA"]
    assert len(rows) == 99
    assert all(row["tile_status_2022"] == "disclosed" for row in rows)
    assert sum(float(row["tile_acres_2022"]) for row in rows) == 13016679


def test_drainage_v2_corrects_disclosed_counties_and_leaves_withheld_counties():
    path = ROOT / "data" / "us_county_frtopo_drainage_AN_v4.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    computed = [row for row in rows if row["fr_topo_status"] == "computed"]
    assert len(rows) == 3041
    assert len(computed) == 3028
    assert all(row["method"] == "HOLOS.N2O.fr_topo_us_drainage_v2" for row in rows)
    corrected = [row for row in computed if row["correction_status"] == "corrected"]
    unchanged = [row for row in computed if row["correction_status"] == "unchanged_no_disclosed_acres"]
    assert len(corrected) == 2032
    assert len(unchanged) == 996
    assert all(row["tile_status_2022"] in {"withheld", "absent"} for row in unchanged)
    assert all(row["fr_topo_us"] == row["fr_topo_us_v1"] for row in unchanged)
    assert all(float(row["fr_topo_us"]) <= float(row["fr_topo_us_v1"]) + 1e-12 for row in computed)
    agtile = [float(row["agtile_crop_fraction"]) for row in computed]
    assert min(agtile) == 0.0
    assert max(agtile) < 1.0


def test_soil_v4_national_ratio_and_unchanged_indirect():
    path = ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v4.csv"
    rows = {
        row["variant"]: row
        for row in csv.DictReader(path.open(encoding="utf-8"))
        if row["variant"].startswith("D_allocated:")
    }
    assert rows["D_allocated:soil_N2O"]["v2_over_epa"] == "0.4666"
    assert rows["D_allocated:soil_direct"]["v2_over_epa"] == "0.4507"
    assert rows["D_allocated:soil_indirect"]["before_over_epa"] == "0.6140"
    assert rows["D_allocated:soil_indirect"]["v2_over_epa"] == "0.6140"
    assert rows["D_allocated:soil_N2O"]["adjusted_counties"] == "2988"


def test_arid_diagnosis_counts_prp_and_does_not_invent_fsom():
    path = ROOT / "data" / "us_arid_soil_n2o_diagnosis_AN_v1.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert [row["state"] for row in rows] == ["AZ", "NM", "MT", "WY", "CO", "ID", "WA", "OR", "UT"]
    assert all(float(row["ghgsim_PRP"]) > 0.0 for row in rows)
    assert all(row["ghgsim_F_SOM"] == "0" and row["ghgsim_grass_residue"] == "0" for row in rows)
    az = rows[0]
    assert az["ghgsim_over_epa"] == "0.0545"
    assert float(az["epa_grassland_direct_Tg"]) > float(az["epa_cropland_direct_Tg"])


def test_2019_default_path_matches_the_previous_category_check():
    manifest = json.loads((ROOT / "data" / "us_county_ipcc2019_defaults_manifest_AN_v1.json").read_text())
    assert len(manifest["checks"]) == 7
    assert all(item["value"] in {0.59, 0.4, 650.0, 0.0047} for item in manifest["checks"])
    before = {
        (row["variant"], row["category"]): row["ghgsim_2019_over_epa"]
        for row in csv.DictReader((ROOT / "data" / "us_state_epa_consistency_national_AN_v3.csv").open())
    }
    after = {
        (row["variant"], row["category"]): row["ghgsim_2019_over_epa"]
        for row in csv.DictReader((ROOT / "data" / "us_state_epa_consistency_national_AN_v4.csv").open())
    }
    assert before == after
    assert after[("D_allocated", "soil_N2O")] == "0.2833"
    assert after[("D_allocated", "enteric_CH4")] == "0.9511"
