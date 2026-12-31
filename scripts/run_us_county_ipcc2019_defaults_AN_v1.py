"""US county and national path that selects the IPCC 2019 latest-guidance defaults.

The existing county run, scripts/run_us_county_2006_vs_2019_AN_v2.py, already
reads IPCC 2019 cells from data/ipcc_params_AN_v10.csv. It does not read
Holos parameter files. This path checks that the flipped US defaults in
data/holos_params_us_AN_v5.csv match those IPCC 2019 cells, then writes a
new manifest. It does not overwrite the v2 county results.

The 50-state category check is written by
scripts/compare_us_state_epa_AN_v4.py from the same county file.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IPCC = ROOT / "data" / "ipcc_params_AN_v10.csv"
HOLOS = ROOT / "data" / "holos_params_us_AN_v5.csv"
COUNTY = ROOT / "data" / "us_county_2006_vs_2019_AN_v2.csv.gz"
OUT = ROOT / "data" / "us_county_ipcc2019_defaults_manifest_AN_v1.json"

# Holos v5 default key -> IPCC 2019 key used by the county path.
PAIRS = (
    ("HOLOS.Nrate.dairy|VT", "IPCC2019.Nrate.dairy|north_america"),
    ("HOLOS.Nrate.dairy|DE", "IPCC2019.Nrate.dairy|north_america"),
    ("HOLOS.Nrate.beef|VT", "IPCC2019.Nrate.other_cattle|north_america"),
    ("HOLOS.Nrate.beef|DE", "IPCC2019.Nrate.other_cattle|north_america"),
    ("HOLOS.TAM.dairy|VT", "IPCC2019.TAM.dairy|north_america"),
    ("HOLOS.TAM.dairy|DE", "IPCC2019.TAM.dairy|north_america"),
    ("HOLOS.MCF.pasture|US", "IPCC2019.MCF.pasture|all"),
)


def load_values(path: Path) -> dict[str, float]:
    values = {}
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            values[row["key"]] = float(row["value"])
    return values


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    if not COUNTY.exists():
        raise SystemExit(f"missing county results {COUNTY}")
    ipcc = load_values(IPCC)
    holos = load_values(HOLOS)
    checks = []
    for holos_key, ipcc_key in PAIRS:
        left = holos[holos_key]
        right = ipcc[ipcc_key]
        if left != right:
            raise SystemExit(f"{holos_key} {left} != {ipcc_key} {right}")
        checks.append({"holos_key": holos_key, "ipcc_key": ipcc_key, "value": left})
    manifest = {
        "path": "us_county_ipcc2019_defaults_AN_v1",
        "county_results": str(COUNTY.relative_to(ROOT)),
        "ipcc_params": str(IPCC.relative_to(ROOT)),
        "holos_params_checked": str(HOLOS.relative_to(ROOT)),
        "note": (
            "County Tier 1 already uses IPCC 2019 Nrate, TAM, pasture MCF, "
            "EF3PRP, and EF1. Holos v5 defaults match those IPCC cells. "
            "The v2 county path and its outputs are unchanged."
        ),
        "checks": checks,
    }
    OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}; checks {len(checks)}")


if __name__ == "__main__":
    main()
