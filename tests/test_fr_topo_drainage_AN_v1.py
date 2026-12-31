"""Checks for the drainage FR_Topo derivation and the Canada landform comparison."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_canada_comparison_reports_computed_statistics_only():
    path = ROOT / "data" / "canada_drainage_landform_comparison_AN_v1.csv"
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    national = [
        row
        for row in rows
        if row["group"] == "all_ecodistricts" and row["drainage_definition"] == "poor_plus_very_poor"
    ]
    assert len(national) == 1
    assert national[0]["published_ftopo_table"] == "not_found_in_opened_text"
    assert national[0]["pearson_vs_landform_pwet"] == "0.1153"
    assert int(national[0]["n_ecodistricts"]) == 388


def test_frtopo_v2_computes_connecticut_and_leaves_alaska_and_hawaii_blank():
    path = ROOT / "data" / "us_county_frtopo_drainage_AN_v2.csv"
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    computed = [row for row in rows if row["fr_topo_status"] == "computed"]
    assert len(rows) == 3041
    assert len(computed) == 3028
    ct = [row for row in rows if row["state"] == "CT"]
    assert len(ct) == 8
    assert all(row["fr_topo_status"] == "computed" for row in ct)
    outside = [row for row in rows if row["state"] in {"AK", "HI"}]
    assert outside
    assert all(row["fr_topo_us"] == "" for row in outside)


def test_soil_n2o_v3_uses_connecticut_complete_frtopo_and_leaves_indirect_unchanged():
    path = ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v3.csv"
    with path.open(encoding="utf-8") as handle:
        rows = {
            row["variant"]: row
            for row in csv.DictReader(handle)
            if row["variant"].startswith("D_allocated:")
        }
    soil = rows["D_allocated:soil_N2O"]
    direct = rows["D_allocated:soil_direct"]
    indirect = rows["D_allocated:soil_indirect"]
    assert soil["before_over_epa"] == "0.2833"
    assert soil["after_over_epa"] == "0.5461"
    assert soil["adjusted_counties"] == "2988"
    assert direct["before_over_epa"] == "0.2476"
    assert direct["after_over_epa"] == "0.5387"
    assert indirect["before_over_epa"] == indirect["after_over_epa"] == "0.6140"
    assert indirect["before_MMT"] == indirect["after_MMT"]


def test_frtopo_drainage_file_labels_the_method_and_does_not_fill_missing_counties():
    path = ROOT / "data" / "us_county_frtopo_drainage_AN_v1.csv"
    assert path.exists()
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    computed = 0
    for row in rows:
        assert row["method"] == "HOLOS.N2O.fr_topo_us_drainage_v1"
        if row["fr_topo_status"] == "computed":
            value = float(row["fr_topo_us"])
            assert 0.0 <= value <= 1.0
            computed += 1
        else:
            assert row["fr_topo_us"] == ""
            assert row["reason"]
    assert computed > 0
