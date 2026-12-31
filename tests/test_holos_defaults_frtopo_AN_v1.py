"""Checks for the IPCC default flip and the US FR_Topo derivation."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _rows(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return {row["key"]: row for row in csv.DictReader(handle)}


def test_us_defaults_follow_ipcc_2006_and_keep_named_forks():
    rows = _rows(ROOT / "data" / "holos_params_us_AN_v4.csv")
    assert rows["HOLOS.Nrate.dairy|VT"]["value"] == "0.44"
    assert rows["HOLOS.Nrate.dairy|DE"]["value"] == "0.44"
    assert rows["HOLOS.Nrate.dairy|VT"]["table"] == "Table 10.19"
    assert rows["HOLOS.Nrate.dairy|VT"]["page"] == "10.59"
    assert rows["HOLOS.B0.beef|VT"]["value"] == "0.19"
    assert rows["HOLOS.B0.beef|DE"]["value"] == "0.19"
    assert rows["HOLOS.B0.beef|VT"]["table"] == "Table 10A-5"
    assert rows["HOLOS.B0.beef|VT"]["page"] == "10.78"
    assert rows["HOLOS.MCF.pasture|US"]["value"] == "0.01"
    assert rows["HOLOS.MCF.pasture|US"]["page"] == "10.44"
    assert rows["HOLOS.Nrate.dairy|VT.holos_asia_0.47"]["value"] == "0.47"
    assert rows["HOLOS.B0.beef|VT.holos_0.17"]["value"] == "0.17"
    assert rows["HOLOS.B0.beef|VT.epa_feedlot_0.33"]["value"] == "0.33"
    assert rows["HOLOS.MCF.pasture|US_15C"]["value"] == "0.015"
    assert rows["HOLOS.MCF.pasture|US_warm"]["value"] == "0.02"


def test_canada_defaults_follow_ipcc_2006_and_keep_named_forks():
    rows = _rows(ROOT / "data" / "holos_params_canada_AN_v11.csv")
    assert rows["HOLOS.B0.beef|canada"]["value"] == "0.19"
    assert rows["HOLOS.MCF.pasture|cool"]["value"] == "0.01"
    assert rows["HOLOS.B0.beef|canada.holos_0.17"]["value"] == "0.17"
    assert rows["HOLOS.MCF.pasture|cool.holos_0.015"]["value"] == "0.015"
    assert rows["HOLOS.Nrate.dairy|canada"]["value"] == "0.44"
    assert rows["HOLOS.Ym.dairy_lactating|canada"]["value"] == "5.6"


def test_named_fork_register_lists_flipped_holos_values():
    forks = json.loads(
        (ROOT / "data" / "holos_named_forks_defaults_AN_v1.json").read_text(encoding="utf-8")
    )
    ids = {row["id"] for row in forks}
    assert "HOLOS.Nrate.dairy.us_asia_0.47" in ids
    assert "HOLOS.B0.beef.holos_0.17" in ids
    assert "HOLOS.MCF.pasture.us_warm_0.02" in ids
    assert "HOLOS.MCF.pasture.canada_cool_holos_0.015" in ids


def test_frtopo_output_does_not_invent_a_county_value():
    path = ROOT / "data" / "us_county_frtopo_AN_v1.csv"
    assert path.exists()
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    for row in rows:
        assert row["fr_topo"] == ""
        assert row["fr_topo_status"] == "not_assigned"
        assert "not assigned" in row["reason"].lower() or "FR_Topo not assigned" in row["reason"]
