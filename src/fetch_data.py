"""Download the latest Vacant Properties dataset from the Syracuse Open Data portal.

This script is *optional*. The repository ships a 520-row synthetic sample
(data/raw/vacant_properties_sample.csv) so the pipeline runs without
network access. Run this script to replace the sample with live city data.

Usage:
    python src/fetch_data.py
"""
from __future__ import annotations

from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Two mirror URLs — the portal sometimes reorganises links.
LIVE_URLS = [
    (
        "https://hub.arcgis.com/api/download/v1/items/"
        "c23882a4f7904747ab7a4cab637d912d/csv?redirect=true&layers=0"
    ),
    "https://data.syr.gov/datasets/c23882a4f7904747ab7a4cab637d912d_0.csv",
]


def fetch_live_dataset(timeout: int = 90) -> Path:
    """Try each URL in order and save the first successful response."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    output_path = RAW_DIR / "vacant_properties_live.csv"

    last_error: Exception | None = None
    for url in LIVE_URLS:
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            output_path.write_bytes(resp.content)
            print(f"✓ Downloaded {len(resp.content):,} bytes → {output_path}")
            return output_path
        except Exception as exc:
            last_error = exc
            print(f"✗ {url[:60]}… failed: {exc}")

    raise RuntimeError(
        "Could not download the live Syracuse dataset from any mirror. "
        "Use the bundled sample file instead, or update LIVE_URLS."
    ) from last_error


if __name__ == "__main__":
    fetch_live_dataset()
