"""Write the latest-guidance default files. Does not overwrite earlier versions.

IPCC 2019 Refinement cells already verified in data/ipcc_params_AN_v10.csv
become the defaults where the current Holos keys store an IPCC 2006, Holos,
or EPA value for the same quantity. Earlier values are appended as named forks.

Lactating dairy Ym is not flipped: Table 10.12 (Updated) has four diet cells,
and Annex 10A.1 North America digestibility is 71 percent with no NDF cell.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
US_IN = ROOT / "data" / "holos_params_us_AN_v4.csv"
CA_IN = ROOT / "data" / "holos_params_canada_AN_v11.csv"
US_OUT = ROOT / "data" / "holos_params_us_AN_v5.csv"
CA_OUT = ROOT / "data" / "holos_params_canada_AN_v12.csv"
TRACE_IN = ROOT / "data" / "coefficient_trace_AN_v13.csv"
TRACE_OUT = ROOT / "data" / "coefficient_trace_AN_v14.csv"
FORKS_OUT = ROOT / "data" / "holos_named_forks_defaults_AN_v2.json"

IPCC2019 = "https://www.ipcc-nggip.iges.or.jp/public/2019rf/vol4.html"
IPCC2006 = "https://www.ipcc-nggip.iges.or.jp/public/2006gl/"


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def write_rows(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def fork_row(template: dict[str, str], key: str, value: str, source: str, table: str, page: str, note: str, status: str) -> dict[str, str]:
    row = dict(template)
    row["key"] = key
    row["value"] = value
    row["source_doi_or_url"] = source
    row["table"] = table
    row["page"] = page
    row["status"] = status
    row["verified_by"] = "latest guidance AN_v1"
    row["verified_date"] = "2026-12-31"
    row["notes"] = note
    row["dist_lower"] = ""
    row["dist_upper"] = ""
    return row


def set_default(row: dict[str, str], value: str, source: str, table: str, page: str, note: str) -> None:
    row["value"] = value
    row["source_doi_or_url"] = source
    row["table"] = table
    row["page"] = page
    row["status"] = "VERIFIED"
    row["verified_by"] = "latest guidance AN_v1; IPCC 2019 cell already in ipcc_params_AN_v10.csv"
    row["verified_date"] = "2026-12-31"
    row["notes"] = note
    row["dist_lower"] = ""
    row["dist_upper"] = ""


def main() -> None:
    us_fields, us_rows = read_rows(US_IN)
    ca_fields, ca_rows = read_rows(CA_IN)
    us = {row["key"]: row for row in us_rows}
    ca = {row["key"]: row for row in ca_rows}

    for state in ("VT", "DE"):
        dairy = us[f"HOLOS.Nrate.dairy|{state}"]
        us_rows.append(
            fork_row(
                dairy,
                f"HOLOS.Nrate.dairy|{state}.ipcc2006_0.44",
                "0.44",
                IPCC2006,
                "Table 10.19",
                "10.59",
                "Named fork. IPCC 2006 North America dairy Nrate. Previous default. Not the default.",
                "VERIFIED",
            )
        )
        set_default(
            dairy,
            "0.59",
            IPCC2019,
            "Table 10.19 (Updated)",
            "10.83",
            "Default flipped to IPCC 2019 Table 10.19 (Updated) p. 10.83 North America dairy Nrate 0.59. IPCC 2006 0.44 and Asia 0.47 kept as named forks.",
        )
        beef = us[f"HOLOS.Nrate.beef|{state}"]
        us_rows.append(
            fork_row(
                beef,
                f"HOLOS.Nrate.beef|{state}.ipcc2006_0.31",
                "0.31",
                IPCC2006,
                "Table 10.19",
                "10.59",
                "Named fork. IPCC 2006 North America other cattle Nrate. Previous default. Not the default.",
                "VERIFIED",
            )
        )
        set_default(
            beef,
            "0.4",
            IPCC2019,
            "Table 10.19 (Updated)",
            "10.83",
            "Default flipped to IPCC 2019 Table 10.19 (Updated) p. 10.83 North America other cattle Nrate 0.40. IPCC 2006 0.31 kept as a named fork.",
        )
        for kind, new, old in (("dairy", "650", us[f"HOLOS.TAM.dairy|{state}"]["value"]), ("beef", "407", us[f"HOLOS.TAM.beef|{state}"]["value"])):
            tam = us[f"HOLOS.TAM.{kind}|{state}"]
            us_rows.append(
                fork_row(
                    tam,
                    f"HOLOS.TAM.{kind}|{state}.epa_{old}",
                    old,
                    tam["source_doi_or_url"],
                    tam["table"],
                    tam["page"],
                    f"Named fork. Previous US default from EPA 2025 Table A-177. Not the default.",
                    "VERIFIED",
                )
            )
            table = "Table 10A.5 (New)"
            note = (
                "Default flipped to IPCC 2019 Table 10A.5 (New) p. 10.117 North America dairy cattle mass 650 kg. EPA value kept as a named fork."
                if kind == "dairy"
                else "Default flipped to IPCC 2019 Table 10A.5 (New) p. 10.117 North America other cattle mass 407 kg. The US beef key has no separate 2019 subclass cell. EPA value kept as a named fork."
            )
            set_default(tam, new, IPCC2019, table, "10.117", note)

    pasture = us["HOLOS.MCF.pasture|US"]
    us_rows.append(
        fork_row(
            pasture,
            "HOLOS.MCF.pasture|US.ipcc2006_0.01",
            "0.01",
            IPCC2006,
            "Table 10.17",
            "10.44",
            "Named fork. IPCC 2006 pasture MCF for the VT and DE county temperatures. Previous default. Not the default.",
            "VERIFIED",
        )
    )
    set_default(
        pasture,
        "0.0047",
        IPCC2019,
        "Table 10.17 (Updated) (cont.)",
        "10.69",
        "Default flipped to IPCC 2019 Table 10.17 (Updated) continued p. 10.69 pasture MCF 0.0047. Use with B0 0.19. IPCC 2006 climate cells kept as named forks.",
    )
    # The selectable 2019 row is now the default value. Keep the row and mark it.
    if "HOLOS.MCF.pasture|US.ipcc2019" in us:
        us["HOLOS.MCF.pasture|US.ipcc2019"]["notes"] = (
            "Same IPCC 2019 pasture MCF as the default in this file. Kept so the earlier selectable key remains readable."
        )

    for key, table, page, note in (
        ("HOLOS.B0.dairy|VT", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.24. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67 North America dairy B0."),
        ("HOLOS.B0.dairy|DE", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.24. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67 North America dairy B0."),
        ("HOLOS.B0.beef|VT", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.19. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67 non-dairy cattle North America."),
        ("HOLOS.B0.beef|DE", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.19. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67 non-dairy cattle North America."),
        ("HOLOS.MCF.solid_storage|US", "Table 10.17 (Updated)", "10.68", "Value unchanged at 0.04. The US key is the 15 C cell. IPCC 2019 temperate solid-storage MCF is also 0.04."),
        ("HOLOS.MCF.daily_spread|US", "Table 10.17 (Updated)", "10.68", "Value unchanged at 0.005. The US key is the 15 C cell. IPCC 2019 temperate daily-spread MCF is also 0.005."),
    ):
        row = us[key]
        row["source_doi_or_url"] = IPCC2019
        row["table"] = table
        row["page"] = page
        row["notes"] = note
        row["verified_by"] = "latest guidance AN_v1"
        row["verified_date"] = "2026-12-31"

    # Canada cattle and pasture.
    dairy = ca["HOLOS.Nrate.dairy|canada"]
    ca_rows.append(fork_row(dairy, "HOLOS.Nrate.dairy|canada.ipcc2006_0.44", "0.44", IPCC2006, "Table 10.19", "10.59", "Named fork. IPCC 2006 North America dairy Nrate. Previous default. Not the default.", "VERIFIED"))
    set_default(dairy, "0.59", IPCC2019, "Table 10.19 (Updated)", "10.83", "Default flipped to IPCC 2019 Table 10.19 (Updated) p. 10.83 North America dairy Nrate 0.59.")
    beef = ca["HOLOS.Nrate.beef|canada"]
    ca_rows.append(fork_row(beef, "HOLOS.Nrate.beef|canada.ipcc2006_0.31", "0.31", IPCC2006, "Table 10.19", "10.59", "Named fork. IPCC 2006 North America other cattle Nrate. Previous default. Not the default.", "VERIFIED"))
    set_default(beef, "0.4", IPCC2019, "Table 10.19 (Updated)", "10.83", "Default flipped to IPCC 2019 Table 10.19 (Updated) p. 10.83 North America other cattle Nrate 0.40.")

    pasture = ca["HOLOS.MCF.pasture|cool"]
    ca_rows.append(fork_row(pasture, "HOLOS.MCF.pasture|cool.ipcc2006_0.01", "0.01", IPCC2006, "Table 10.17", "10.44", "Named fork. IPCC 2006 cool pasture MCF. Previous default. Not the default.", "VERIFIED"))
    set_default(pasture, "0.0047", IPCC2019, "Table 10.17 (Updated) (cont.)", "10.69", "Default flipped to IPCC 2019 Table 10.17 (Updated) continued p. 10.69 pasture MCF 0.0047 for all climates.")

    barley = ca["HOLOS.Ym.beef_finisher_barley|canada"]
    ca_rows.append(fork_row(barley, "HOLOS.Ym.beef_finisher_barley|canada.holos_3.5", "3.5", barley["source_doi_or_url"], barley["table"], barley["page"], "Named fork. Previous Holos barley-finisher Ym. Not the default.", "SOURCE-TRACED"))
    ca_rows.append(fork_row(barley, "HOLOS.Ym.beef_finisher_barley|canada.ipcc2006_3.0", "3.0", IPCC2006, "Table 10.12", "10.30", "Named fork. IPCC 2006 feedlot Ym. Not the default.", "VERIFIED"))
    set_default(barley, "4.0", IPCC2019, "Table 10.12 (Updated)", "10.46", "Default flipped to IPCC 2019 Table 10.12 (Updated) p. 10.46 feedlot other grains, 0-15% forage, Ym 4.0. Barley is not steam-flaked corn.")

    for key in ("HOLOS.TAM.dairy_lactating|canada", "HOLOS.TAM.dairy_dry|canada"):
        tam = ca[key]
        ca_rows.append(fork_row(tam, f"{key}.holos_687", "687", tam["source_doi_or_url"], tam["table"], tam["page"], "Named fork. Previous Holos dairy TAM. Not the default.", "SOURCE-TRACED"))
        ca_rows.append(fork_row(tam, f"{key}.ipcc2006_604", "604", IPCC2006, "Table 10A-4", "10.77", "Named fork. IPCC 2006 North America dairy mass. Not the default.", "VERIFIED"))
        set_default(tam, "650", IPCC2019, "Table 10A.5 (New)", "10.117", "Default flipped to IPCC 2019 Table 10A.5 (New) p. 10.117 North America dairy cattle mass 650 kg.")

    for key in ("HOLOS.TAM.beef_cow_lactating|canada", "HOLOS.TAM.beef_cow_dry|canada"):
        tam = ca[key]
        ca_rows.append(fork_row(tam, f"{key}.holos_610", "610", tam["source_doi_or_url"], tam["table"], tam["page"], "Named fork. Previous Holos beef-cow TAM. Not the default.", "SOURCE-TRACED"))
        set_default(tam, "407", IPCC2019, "Table 10A.5 (New)", "10.117", "Default flipped to IPCC 2019 Table 10A.5 (New) p. 10.117 North America other cattle mass 407 kg. The table has no separate beef-cow cell.")

    swine_poultry = (
        ("HOLOS.Nrate.market_swine|ipcc2006_na", "0.46", "0.42", "Table 10.19 (Updated)", "10.83", "Table 10.19", "10.59"),
        ("HOLOS.TAM.market_swine|ipcc2006_na", "61", "46", "Table 10A.5 (New)", "10.117", "Table 10A-7", "10.80"),
        ("HOLOS.TAM.breeding_swine|ipcc2006_na", "184", "198", "Table 10A.5 (New)", "10.117", "Table 10A-8", "10.81"),
        ("HOLOS.Nrate.layers|ipcc2006_na", "1.13", "0.83", "Table 10.19 (Updated)", "10.83", "Table 10.19", "10.59"),
        ("HOLOS.TAM.layers|ipcc2006_na", "1.5", "1.8", "Table 10A.5 (New)", "10.117", "Table 10A-9", "10.82"),
        ("HOLOS.Nrate.broilers|ipcc2006_na", "1.59", "1.10", "Table 10.19 (Updated)", "10.83", "Table 10.19", "10.59"),
        ("HOLOS.TAM.broilers|ipcc2006_na", "1.4", "0.9", "Table 10A.5 (New)", "10.117", "Table 10A-9", "10.82"),
    )
    for key, new, old, table19, page19, table06, page06 in swine_poultry:
        row = ca[key]
        ca_rows.append(fork_row(row, f"{key}.ipcc2006_{old}", old, IPCC2006, table06, page06, "Named fork. IPCC 2006 value. Previous default. Not the default.", "VERIFIED"))
        set_default(row, new, IPCC2019, table19, page19, f"Default flipped to IPCC 2019 {table19} p. {page19}. IPCC 2006 {old} kept as a named fork.")

    for key, table, page, note in (
        ("HOLOS.B0.dairy|canada", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.24. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67."),
        ("HOLOS.B0.beef|canada", "Table 10.16A (Updated)", "10.67", "Value unchanged at 0.19. Citation updated to IPCC 2019 Table 10.16A (Updated) p. 10.67."),
        ("HOLOS.MCF.solid_storage|cool", "Table 10.17 (Updated)", "10.68", "Value unchanged at 0.02. IPCC 2019 cool solid-storage MCF is also 0.02."),
        ("HOLOS.MCF.solid_storage|temperate", "Table 10.17 (Updated)", "10.68", "Value unchanged at 0.04. IPCC 2019 temperate solid-storage MCF is also 0.04."),
        ("HOLOS.MCF.daily_spread|cool", "Table 10.17 (Updated)", "10.68", "Value unchanged at 0.001. IPCC 2019 cool daily-spread MCF is also 0.001."),
        ("HOLOS.Nrate.breeding_swine|ipcc2006_na", "Table 10.19 (Updated)", "10.83", "Value unchanged at 0.24. IPCC 2019 North America breeding swine Nrate is also 0.24."),
        ("HOLOS.Nrate.turkeys|ipcc2006_na", "Table 10.19 (Updated)", "10.83", "Value unchanged at 0.74. IPCC 2019 turkey Nrate is also 0.74."),
        ("HOLOS.TAM.turkeys|ipcc2006_na", "Table 10A.5 (New)", "10.117", "Value unchanged at 6.8. IPCC 2019 turkey mass is also 6.8."),
    ):
        row = ca[key]
        row["source_doi_or_url"] = IPCC2019
        row["table"] = table
        row["page"] = page
        row["notes"] = note
        row["verified_by"] = "latest guidance AN_v1"
        row["verified_date"] = "2026-12-31"
        row["status"] = "VERIFIED"

    write_rows(US_OUT, us_fields, us_rows)
    write_rows(CA_OUT, ca_fields, ca_rows)

    trace_fields, trace_rows = read_rows(TRACE_IN)
    existing = {row["param"] for row in trace_rows}
    additions = [
        ("HOLOS.Ym.beef_finisher_barley|canada.holos_3.5", "3.5", "Named fork of the previous Holos barley-finisher Ym."),
        ("HOLOS.TAM.dairy_lactating|canada.holos_687", "687", "Named fork of the previous Holos dairy lactating TAM."),
        ("HOLOS.TAM.dairy_dry|canada.holos_687", "687", "Named fork of the previous Holos dairy dry TAM."),
        ("HOLOS.TAM.beef_cow_lactating|canada.holos_610", "610", "Named fork of the previous Holos beef-cow lactating TAM."),
        ("HOLOS.TAM.beef_cow_dry|canada.holos_610", "610", "Named fork of the previous Holos beef-cow dry TAM."),
    ]
    template = {field: "" for field in trace_fields}
    for param, value, note in additions:
        if param in existing:
            continue
        row = dict(template)
        row["param"] = param
        row["value"] = value
        row["units"] = "kg" if "TAM" in param else "% GE"
        row["where used"] = "named fork; not the default"
        row["claimed source"] = "Holos"
        row["source checked Y/N"] = "Y"
        row["found value"] = note
        row["status"] = "HOLOS-ONLY"
        row["note"] = note
        trace_rows.append(row)
    write_rows(TRACE_OUT, trace_fields, trace_rows)

    forks = [
        {"id": "HOLOS.Nrate.dairy.ipcc2006_0.44", "default_value": 0.59, "fork_value": 0.44, "source": "IPCC 2019 Table 10.19 (Updated) p. 10.83; fork IPCC 2006 Table 10.19 p. 10.59"},
        {"id": "HOLOS.Nrate.beef.ipcc2006_0.31", "default_value": 0.4, "fork_value": 0.31, "source": "IPCC 2019 Table 10.19 (Updated) p. 10.83; fork IPCC 2006 Table 10.19 p. 10.59"},
        {"id": "HOLOS.MCF.pasture.ipcc2006", "default_value": 0.0047, "fork_value": 0.01, "source": "IPCC 2019 Table 10.17 (Updated) continued p. 10.69; fork IPCC 2006 Table 10.17 p. 10.44"},
        {"id": "HOLOS.Ym.beef_finisher_barley.holos_3.5", "default_value": 4.0, "fork_value": 3.5, "source": "IPCC 2019 Table 10.12 (Updated) p. 10.46; fork Holos 3.5"},
        {"id": "HOLOS.TAM.dairy.holos_687", "default_value": 650, "fork_value": 687, "source": "IPCC 2019 Table 10A.5 (New) p. 10.117; fork Holos 687"},
        {"id": "HOLOS.TAM.beef_cow.holos_610", "default_value": 407, "fork_value": 610, "source": "IPCC 2019 Table 10A.5 (New) p. 10.117; fork Holos 610"},
        {"id": "HOLOS.TAM.us_epa", "default_value": "650 dairy; 407 beef", "fork_value": "EPA 2025 Table A-177", "source": "IPCC 2019 Table 10A.5 (New) p. 10.117; fork EPA 2025 Table A-177"},
        {"id": "HOLOS.YM.dairy", "default_value": 5.6, "fork_value": 6.5, "source": "Not flipped. IPCC 2019 Table 10.12 (Updated) p. 10.46 needs milk class, digestibility, and NDF. NDF was not opened for this key."},
    ]
    if FORKS_OUT.exists():
        raise SystemExit(f"refusing to overwrite {FORKS_OUT}")
    import json

    FORKS_OUT.write_text(json.dumps(forks, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {US_OUT.name}, {CA_OUT.name}, {TRACE_OUT.name}, {FORKS_OUT.name}")


if __name__ == "__main__":
    main()
