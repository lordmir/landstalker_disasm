"""Extract packed assets from verified, unexpanded Landstalker ROMs."""

import argparse
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets_packed"
ROM_HASHES = {
    "us": "ad9f49cf2d528ee40fab74f8687ed908036873e54a7dd30c5dc32286c29fc614",
    "jp": "d0c2080a7890bd908dcb698173266d2326e7bba8f701afba1104c9e67d6c116a",
    "eur": "1db4914301afc14beb1f66090cda12be943355d5083d61056492aeb18e8d581f",
    "fr": "909f5fd141edbede56e6e54402dc61c0c4320edd75991323a37bc74222234fc8",
    "de": "22b4e3dbca86dc179ee279fbcee9ce1569e6e21006815557ffd17a81d80647de",
    "beta": "64f4d40a45356107f00ad819e4fde792b1a413c6a22672a57ab8b4caf3c12a56",
}


def manifest():
    # Offsets are hexadecimal addresses of INCBIN directives in the original
    # listings. Expanded listings add/remove paths but never supply ROM data.
    with (ROOT / "metadata/rom_assets.csv").open(newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def identify(data):
    digest = hashlib.sha256(data).hexdigest()
    for region, expected in ROM_HASHES.items():
        if digest == expected:
            return region
    raise ValueError(f"Unknown ROM (SHA-256 {digest}). Use an unmodified, headerless 2 MiB dump.")


def extract(roms, force=False):
    written = kept = 0
    for row in manifest():
        for region, data in roms.items():
            if row[region]:
                break
        else:
            continue
        path = ASSETS / row["path"]
        start = int(row[region], 16)
        size = int(row["size"])
        asset = data[start:start + size]
        if len(asset) != size:
            raise ValueError(f"Invalid asset range for {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and not force:
            if path.read_bytes() != asset:
                print(f"Keeping modified file {path}")
            kept += 1
            continue
        path.write_bytes(asset)
        written += 1
    print(f"Extracted {written} assets, kept {kept} existing files.")


def check(region, expanded):
    missing = []
    for row in manifest():
        needed = bool(row[region])
        if expanded:
            changes = row["expanded_changes"].split()
            needed = (needed or "+" + region in changes) and "-" + region not in changes
        if needed and not (ASSETS / row["path"]).is_file():
            missing.append(row)
    if missing:
        sources = [r.upper() for r in ROM_HASHES if missing[0][r]]
        raise ValueError(
            f"Missing {len(missing)} assets, including {missing[0]['path']} "
            f"(available in {', '.join(sources)}). "
            "Run tools/build/extract_assets.py with the required ROMs. See README.md."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roms", nargs="*", type=Path, metavar="ROM")
    parser.add_argument("--force", action="store_true", help="overwrite existing assets")
    parser.add_argument("--check", type=str.lower, choices=ROM_HASHES, help="check build inputs")
    parser.add_argument("--expanded", action="store_true", help="check expanded build inputs")
    args = parser.parse_args()
    try:
        if args.check:
            if args.roms or args.force:
                parser.error("--check cannot be combined with extraction")
            check(args.check, args.expanded)
            return
        if not args.roms or args.expanded:
            parser.error("provide ROM files or use --check REGION [--expanded]")
        roms = {}
        for path in args.roms:
            data = path.read_bytes()
            region = identify(data)
            print(f"{path} ({region.upper()})")
            roms[region] = data
        extract(roms, args.force)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
