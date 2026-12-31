"""Extract EPA state cattle VS and Nex from the opened 2025 Annex 3 Part B PDF.

Table A-156, pages A-354 and A-355, 2022, kg/animal/year. The table footnote
says it was not updated for the 1990-2023 inventory. Values are copied from
the PDF table extractor. A wrapped state name is joined only when the two
pieces are the printed split of one state name. No value is filled.

Holos Section 4.2 also needs crude protein, gross energy, milk, weights,
bedding, and a direct N2O emission factor. Those diet inputs are not in
Table A-156. This file does not invent them.

Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = Path("/tmp/ghgsim_src/epa2025_annex3b.pdf")
OUT = ROOT / "data" / "us_epa_state_cattle_nex_vs_2022_AN_v1.csv"

COLUMNS = (
    "vs_dairy_cow",
    "vs_dairy_heifers",
    "vs_beef_nof_cow",
    "vs_beef_nof_heifers",
    "vs_beef_nof_steer",
    "vs_beef_of_heifers",
    "vs_beef_of_steer",
    "vs_beef_nof_bull",
    "vs_american_bison",
    "nex_dairy_cow",
    "nex_dairy_heifers",
    "nex_beef_nof_cow",
    "nex_beef_nof_heifers",
    "nex_beef_nof_steer",
    "nex_beef_of_heifers",
    "nex_beef_of_steer",
    "nex_beef_nof_bull",
    "nex_american_bison",
)

# Printed line wraps in Table A-156. The joined name is the state name.
WRAPS = {
    ("Massachusett", "s"): "Massachusetts",
    ("New", "Hampshire"): "New Hampshire",
    ("North", "Carolina"): "North Carolina",
    ("South", "Carolina"): "South Carolina",
}


def _number(cell: object) -> str:
    text = str(cell).replace(",", "").strip()
    float(text)
    return text


def _rows_from_page(page: fitz.Page) -> list[list[object]]:
    tables = page.find_tables().tables
    best = max(tables, key=lambda table: len(table.extract()[0]) if table.extract() else 0)
    return best.extract()


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    if not PDF.exists():
        raise SystemExit(f"PDF not found: {PDF}")
    doc = fitz.open(PDF)
    raw: list[tuple[str, list[str]]] = []
    pending_name = ""
    pending_nums: list[str] = []
    for page_index in (112, 113):
        for row in _rows_from_page(doc[page_index]):
            if not row or row[0] is None:
                continue
            name = str(row[0]).replace("\n", " ").strip()
            raw_cells = [cell for cell in row[1:] if cell not in (None, "")]
            if name in {"", "State"} or name.startswith("Volatile") or name.startswith("a ") or name.startswith("b ") or name.startswith("Source"):
                continue
            if any(not str(cell).replace(",", "").replace(".", "", 1).isdigit() for cell in raw_cells):
                continue
            nums = [_number(cell) for cell in raw_cells]
            if pending_name:
                joined = WRAPS.get((pending_name, name))
                if joined is None:
                    raise SystemExit(f"unjoined wrap {pending_name!r} + {name!r}")
                nums = pending_nums + nums
                name = joined
                pending_name = ""
                pending_nums = []
            if len(nums) == 0:
                pending_name = name
                pending_nums = []
                continue
            if len(nums) == 17:
                pending_name = name
                pending_nums = nums
                continue
            if len(nums) != 18:
                raise SystemExit(f"{name} has {len(nums)} numbers, expected 18")
            raw.append((name, nums))
    if pending_name:
        raise SystemExit(f"trailing wrap {pending_name}")
    if len(raw) != 50:
        raise SystemExit(f"expected 50 states, got {len(raw)}: {[name for name, _ in raw]}")

    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "state",
                *COLUMNS,
                "units",
                "year",
                "source",
                "table",
                "page",
                "note",
            ]
        )
        for name, nums in raw:
            writer.writerow(
                [
                    name,
                    *nums,
                    "kg/animal/year",
                    "2022",
                    "EPA Inventory of U.S. Greenhouse Gas Emissions and Sinks: 1990-2023, Annex 3 Part B",
                    "Table A-156",
                    "A-354 to A-355",
                    "Footnote: table not updated for the 1990-2023 inventory. American bison uses beef NOF bull values, per table footnote b.",
                ]
            )
    print(f"wrote {OUT} rows {len(raw)}")


if __name__ == "__main__":
    main()
