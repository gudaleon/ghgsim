"""Checks for the Coastal Plain ditch correction and the NC, DE, MD driver file."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_coastal_plain_file_marks_delaware_and_not_iowa():
    rows = {row["fips"]: row for row in csv.DictReader((ROOT / "data" / "us_county_coastal_plain_AN_v1.csv").open())}
    delaware = [row for row in rows.values() if row["state"] == "DE"]
    iowa = [row for row in rows.values() if row["state"] == "IA"]
    assert delaware and all(row["coastal_plain"] == "yes" for row in delaware)
    assert iowa and all(row["coastal_plain"] == "no" for row in iowa)
    assert sum(1 for row in rows.values() if row["coastal_plain"] == "yes") == 604


def test_v3_uses_the_larger_drainage_acreage_on_the_coastal_plain():
    rows = [
        row
        for row in csv.DictReader((ROOT / "data" / "us_county_frtopo_drainage_AN_v5.csv").open())
        if row["fr_topo_status"] == "computed"
    ]
    assert len(rows) == 3028
    assert all(row["method"] == "HOLOS.N2O.fr_topo_us_drainage_v3" for row in rows)
    coastal = [row for row in rows if row["coastal_plain"] == "yes" and row["drained_acres_primary"]]
    assert coastal
    for row in coastal:
        tile = float(row["tile_acres_2022"]) if row["tile_status_2022"] == "disclosed" else None
        ditch = float(row["ditch_acres_2022"]) if row["ditch_status_2022"] == "disclosed" else None
        expected = max(value for value in (tile, ditch) if value is not None)
        assert float(row["drained_acres_primary"]) == expected
        assert float(row["fr_topo_us"]) <= float(row["fr_topo_us_v2"]) + 1e-12


def test_soil_v5_national_ratios_and_focus_states():
    national = {
        row["variant"]: row
        for row in csv.DictReader((ROOT / "data" / "us_state_soil_n2o_frtopo_national_AN_v5.csv").open())
    }
    assert national["D_allocated:v1"]["soil_over_epa"] == "0.5461"
    assert national["D_allocated:v2"]["soil_over_epa"] == "0.4666"
    assert national["D_allocated:v3"]["soil_over_epa"] == "0.4395"
    states = {
        row["state"]: row
        for row in csv.DictReader((ROOT / "data" / "us_state_soil_n2o_frtopo_AN_v5.csv").open())
        if row["variant"] == "D_allocated"
    }
    assert states["NC"]["v3_over_epa"] == "1.7563"
    assert states["DE"]["v3_over_epa"] == "1.6533"
    assert states["MD"]["v3_over_epa"] == "1.2351"
    assert states["MS"]["v3_over_epa"] == "0.8340"


def test_nc_de_md_overshoot_is_absent_before_fr_topo():
    rows = list(csv.DictReader((ROOT / "data" / "us_nc_de_md_soil_driver_AN_v1.csv").open()))
    assert [row["state"] for row in rows] == ["NC", "DE", "MD"]
    assert all(float(row["before_over_epa"]) < 1.0 for row in rows)
    assert all(float(row["v3_over_epa"]) > 1.0 for row in rows)
    assert all(row["epa_state_N_inputs"].startswith("not_in_opened") for row in rows)
    national = {
        row["item"]: row
        for row in csv.DictReader((ROOT / "data" / "us_national_soil_n_inputs_AN_v1.csv").open())
    }
    assert national["grass_residue"]["ghgsim_kt_N"] == "0"
    assert national["PRP"]["epa_2020_kt_N"] == "4003"
