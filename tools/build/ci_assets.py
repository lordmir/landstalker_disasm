"""Prepare CI assets from a private ZIP without saving ROMs or logging the URL."""

import io
import json
import os
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

from extract_assets import ROM_HASHES, extract, identify

MAX_ARCHIVE = 16 * 1024 * 1024


def download(repo, token):
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("CI_ROMS_REPO must use OWNER/REPOSITORY format.")
    base = f"https://api.github.com/repos/{repo}/releases"

    def fetch(path, accept):
        request = Request(base + path, headers={"Accept": accept})
        # GitHub may redirect asset downloads to a signed storage URL.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
        try:
            with urlopen(request, timeout=60) as response:
                return response.read(MAX_ARCHIVE + 1)
        except HTTPError as error:
            raise ValueError(f"GitHub returned HTTP {error.code}. Check the v1 release "
                             "and CI_ROMS_REPO / CI_ROMS_TOKEN.") from None
        except OSError:
            raise ValueError("GitHub release download failed.") from None

    release = json.loads(fetch("/tags/v1", "application/vnd.github+json"))
    for asset in release["assets"]:
        if asset["name"] == "landstalker_roms.zip":
            data = fetch(f"/assets/{asset['id']}", "application/octet-stream")
            if len(data) > MAX_ARCHIVE:
                raise ValueError("ROM ZIP exceeds 16 MiB.")
            return data
    raise ValueError("The v1 release is missing landstalker_roms.zip.")


def read_roms(data):
    roms = {}
    with ZipFile(io.BytesIO(data)) as archive:
        for entry in archive.infolist():
            if entry.is_dir() or entry.file_size != 2 * 1024 * 1024:
                continue
            rom = archive.read(entry)
            roms[identify(rom)] = rom
    missing = ROM_HASHES.keys() - roms.keys()
    if missing:
        raise ValueError("ROM ZIP missing regions: " + ", ".join(sorted(missing)))
    return roms


def main():
    repo = os.environ.get("CI_ROMS_REPO", "").strip()
    token = os.environ.get("CI_ROMS_TOKEN", "").strip()
    if not repo or not token:
        sys.exit("CI_ROMS_REPO and CI_ROMS_TOKEN are required. Configure both Actions "
                 "secrets in your fork and run a push build. Fork PRs cannot access them.")
    try:
        extract(read_roms(download(repo, token)))
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        sys.exit(f"CI asset preparation failed: {error}")


if __name__ == "__main__":
    main()
