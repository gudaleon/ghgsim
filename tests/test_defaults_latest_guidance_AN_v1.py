"""Latest-guidance defaults. Earlier pinned tests are left unchanged."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _rows(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return {row["key"]: row for row in csv.DictReader(handle)}


def test_us_defaults_follow_ipcc_2019_and_keep_2006_and_epa_forks():
    rows = _rows(ROOT / "data" / "holos_params_us_AN_v5.csv")
    assert rows["HOLOS.Nrate.dairy|VT"]["value"] == "0.59"
    assert rows["HOLOS.Nrate.dairy|DE"]["value"] == "0.59"
    assert rows["HOLOS.Nrate.dairy|VT"]["table"] == "Table 10.19 (Updated)"
    assert rows["HOLOS.Nrate.dairy|VT"]["page"] == "10.83"
    assert rows["HOLOS.Nrate.dairy|VT.ipcc2006_0.44"]["value"] == "0.44"
    assert rows["HOLOS.Nrate.beef|VT"]["value"] == "0.4"
    assert rows["HOLOS.Nrate.beef|VT.ipcc2006_0.31"]["value"] == "0.31"
    assert rows["HOLOS.MCF.pasture|US"]["value"] == "0.0047"
    assert rows["HOLOS.MCF.pasture|US"]["page"] == "10.69"
    assert rows["HOLOS.MCF.pasture|US.ipcc2006_0.01"]["value"] == "0.01"
    assert rows["HOLOS.MCF.pasture|US_15C"]["value"] == "0.015"
    assert rows["HOLOS.MCF.pasture|US_warm"]["value"] == "0.02"
    assert rows["HOLOS.TAM.dairy|VT"]["value"] == "650"
    assert rows["HOLOS.TAM.beef|DE"]["value"] == "407"
    assert rows["HOLOS.TAM.dairy|VT.epa_679.9"]["value"] == "679.9"
    assert rows["HOLOS.Ym.dairy|VT"]["value"] == "5.7"


def test_canada_defaults_follow_ipcc_2019_and_keep_named_forks():
    rows = _rows(ROOT / "data" / "holos_params_canada_AN_v12.csv")
    assert rows["HOLOS.Nrate.dairy|canada"]["value"] == "0.59"
    assert rows["HOLOS.Nrate.dairy|canada.ipcc2006_0.44"]["value"] == "0.44"
    assert rows["HOLOS.Nrate.beef|canada"]["value"] == "0.4"
    assert rows["HOLOS.MCF.pasture|cool"]["value"] == "0.0047"
    assert rows["HOLOS.MCF.pasture|cool.ipcc2006_0.01"]["value"] == "0.01"
    assert rows["HOLOS.MCF.pasture|cool.holos_0.015"]["value"] == "0.015"
    assert rows["HOLOS.Ym.beef_finisher_barley|canada"]["value"] == "4.0"
    assert rows["HOLOS.Ym.beef_finisher_barley|canada"]["page"] == "10.46"
    assert rows["HOLOS.Ym.beef_finisher_barley|canada.holos_3.5"]["value"] == "3.5"
    assert rows["HOLOS.TAM.dairy_lactating|canada"]["value"] == "650"
    assert rows["HOLOS.TAM.dairy_lactating|canada.holos_687"]["value"] == "687"
    assert rows["HOLOS.TAM.beef_cow_lactating|canada"]["value"] == "407"
    assert rows["HOLOS.TAM.beef_cow_lactating|canada.holos_610"]["value"] == "610"
    assert rows["HOLOS.Ym.dairy_lactating|canada"]["value"] == "5.6"
    assert rows["HOLOS.Nrate.broilers|ipcc2006_na"]["value"] == "1.59"
    assert rows["HOLOS.TAM.market_swine|ipcc2006_na"]["value"] == "61"


def test_named_fork_register_lists_latest_guidance_forks():
    forks = json.loads(
        (ROOT / "data" / "holos_named_forks_defaults_AN_v2.json").read_text(encoding="utf-8")
    )
    ids = {row["id"] for row in forks}
    assert "HOLOS.Nrate.dairy.ipcc2006_0.44" in ids
    assert "HOLOS.MCF.pasture.ipcc2006" in ids
    assert "HOLOS.Ym.beef_finisher_barley.holos_3.5" in ids
    assert "HOLOS.YM.dairy" in ids


def test_fifty_state_rerun_matches_the_prior_ipcc_2019_ratios():
    path = ROOT / "data" / "us_state_epa_consistency_before_after_AN_v3.csv"
    with path.open(encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["variant"] == "D_allocated"]
    by_cat = {row["category"]: row for row in rows}
    assert by_cat["enteric_CH4"]["before_2019_over_epa"] == by_cat["enteric_CH4"]["after_2019_over_epa"] == "0.9511"
    assert by_cat["soil_N2O"]["before_2019_over_epa"] == by_cat["soil_N2O"]["after_2019_over_epa"] == "0.2833"
    assert by_cat["total_in_scope"]["after_2019_over_epa"] == "0.6041"
