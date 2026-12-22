"""Check asm68k listings against the assets supplied by each original ROM."""

import re
from pathlib import Path

from extract_assets import ROM_HASHES, manifest


def main():
    rows = list(manifest())
    failed = False
    for region in ROM_HASHES:
        expected = {row["path"] for row in rows if row[region]}
        for suffix in ("", "_expanded"):
            listing = Path(f"landstalker_{region}{suffix}.lst")
            source = listing.read_text(encoding="latin1")
            actual = set(re.findall(r'\bincbin\s+"assets_packed/([^"]+)"', source, re.I))
            if actual != expected:
                failed = True
                print(f"{listing}: unavailable from {region.upper()}: {sorted(actual - expected)}")
                print(f"{listing}: unused assets: {sorted(expected - actual)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
