"""Download Daymet daily temperature at each county internal point for 2022.

Source: Thornton et al. Daymet Version 4 R1, doi:10.3334/ORNLDAAC/2129,
single-pixel API https://daymet.ornl.gov/single-pixel/api/data.
County points are lat_intpt and lon_intpt from data/county_climate_zones_AN_v1.csv.
Daily mean is (tmax + tmin) / 2, the same definition used for county annual
temperature in docs/COUNTY_CLIMATE_ANNUAL_AN_v1.md.

A failed request is recorded as a gap. No temperature is filled in.
Refuses to overwrite the output.
"""

from __future__ import annotations

import csv
import gzip
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POINTS = ROOT / "data" / "county_climate_zones_AN_v1.csv"
OUT = ROOT / "data" / "us_county_daymet_daily_tmean_2022_AN_v1.csv.gz"
GAPS = ROOT / "data" / "us_county_daymet_daily_tmean_2022_gaps_AN_v1.csv"
CACHE = Path("/tmp/ghgsim_src/daymet_2022")
YEAR = 2022
API = "https://daymet.ornl.gov/single-pixel/api/data"


def _fetch(lat: str, lon: str) -> str:
    url = f"{API}?lat={lat}&lon={lon}&vars=tmax,tmin&years={YEAR}"
    last_error = ""
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = str(exc)
            time.sleep(2 ** attempt)
    raise RuntimeError(last_error)


def _parse(text: str) -> list[tuple[str, str, str, str]]:
    lines = text.splitlines()
    header_idx = next(i for i, line in enumerate(lines) if line.startswith("year,yday"))
    rows = []
    for line in lines[header_idx + 1 :]:
        if not line.strip():
            continue
        year, yday, tmax, tmin = [part.strip() for part in line.split(",")]
        rows.append((year, yday, tmax, tmin))
    return rows


def main() -> None:
    if OUT.exists() or GAPS.exists():
        raise SystemExit(f"refusing to overwrite {OUT} or {GAPS}")
    CACHE.mkdir(parents=True, exist_ok=True)
    points = list(csv.DictReader(POINTS.open(encoding="utf-8")))

    def one(point: dict[str, str]) -> tuple[str, list[tuple[str, str, str, str]] | None, str]:
        fips = point["fips"]
        cache = CACHE / f"{fips}.csv"
        try:
            if cache.exists() and cache.stat().st_size > 0:
                text = cache.read_text(encoding="utf-8")
            else:
                text = _fetch(point["lat_intpt"], point["lon_intpt"])
                cache.write_text(text, encoding="utf-8")
            return fips, _parse(text), ""
        except Exception as exc:  # noqa: BLE001 - record the failure, do not fill
            return fips, None, str(exc)

    results: dict[str, tuple[list[tuple[str, str, str, str]] | None, str]] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(one, point) for point in points]
        done = 0
        for future in as_completed(futures):
            fips, rows, error = future.result()
            results[fips] = (rows, error)
            done += 1
            if done % 200 == 0:
                print(f"daymet {done}/{len(points)}", flush=True)

    gap_rows = []
    with gzip.open(OUT, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "fips",
                "state",
                "county",
                "lat_intpt",
                "lon_intpt",
                "year",
                "yday",
                "tmax_c",
                "tmin_c",
                "tmean_c",
                "source",
                "doi",
            ]
        )
        for point in points:
            rows, error = results[point["fips"]]
            if rows is None:
                gap_rows.append(
                    {
                        "fips": point["fips"],
                        "state": point["state"],
                        "county": point["county"],
                        "reason": error,
                    }
                )
                continue
            if len(rows) != 365:
                gap_rows.append(
                    {
                        "fips": point["fips"],
                        "state": point["state"],
                        "county": point["county"],
                        "reason": f"expected 365 days, got {len(rows)}",
                    }
                )
            for year, yday, tmax, tmin in rows:
                tmean = (float(tmax) + float(tmin)) / 2.0
                writer.writerow(
                    [
                        point["fips"],
                        point["state"],
                        point["county"],
                        point["lat_intpt"],
                        point["lon_intpt"],
                        year,
                        yday,
                        tmax,
                        tmin,
                        f"{tmean:.4f}",
                        "Daymet V4 R1 single-pixel nearest 1 km cell",
                        "10.3334/ORNLDAAC/2129",
                    ]
                )
    with GAPS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["fips", "state", "county", "reason"])
        writer.writeheader()
        writer.writerows(gap_rows)
    print(f"wrote {OUT} gaps {len(gap_rows)}")


if __name__ == "__main__":
    main()
