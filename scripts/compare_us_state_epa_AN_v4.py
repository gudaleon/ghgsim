"""Rerun the 50-state EPA consistency check on the IPCC 2019 default path.

Reads the existing county Tier 1 file, whose 2019 columns already use the
IPCC 2019 factors checked by scripts/run_us_county_ipcc2019_defaults_AN_v1.py.
Writes new files. Does not overwrite AN_v2 or AN_v3.
Refuses to overwrite outputs.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "us_state_epa_consistency_AN_v4.csv"
OUT_SOIL = ROOT / "data" / "us_state_soil_n2o_breakdown_AN_v4.csv"
OUT_NAT = ROOT / "data" / "us_state_epa_consistency_national_AN_v4.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epa", default="/tmp/acct/AllStateGHGData90-22_v082924.xlsx")
    args = parser.parse_args()
    for path in (OUT, OUT_SOIL, OUT_NAT):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")

    spec = importlib.util.spec_from_file_location(
        "compare_us_state_epa_AN_v2",
        ROOT / "scripts" / "compare_us_state_epa_AN_v2.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.OUT_SOIL = OUT_SOIL
    module.OUT_NAT = OUT_NAT
    sys.argv = ["compare_us_state_epa_AN_v4.py", "--epa", args.epa]
    module.main()
    print(f"wrote {OUT_NAT}")


if __name__ == "__main__":
    main()
