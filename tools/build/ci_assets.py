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

ARCHIVE = "landstalker_roms.zip"
MAX_ARCHIVE = 16 * 1024 * 1024


def download(repo, token):
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("CI_ROMS_REPO must use OWNER/REPOSITORY format.")
    base = f"https://api.github.com/repos/{repo}"

    def fetch(path, accept="application/vnd.github+json", optional=False):
        request = Request(base + path, headers={"Accept": accept})
        # GitHub may redirect asset downloads to a signed storage URL.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
        try:
            with urlopen(request, timeout=60) as response:
                return response.read(MAX_ARCHIVE + 1)
        except HTTPError as error:
            if optional and error.code == 404:
                return None
            raise ValueError(f"GitHub returned HTTP {error.code}. Check the v1 release "
                             "and CI_ROMS_REPO / CI_ROMS_TOKEN.") from None
        except OSError:
            raise ValueError("GitHub release download failed.") from None

    release = json.loads(fetch("/releases/tags/v1"))
    asset = next((a for a in release["assets"] if a["name"] == ARCHIVE), None)
    if asset is None:
        # Check the paginated attachment list independently of the tag response.
        candidates = []
        total = 0
        page = 1
        while True:
            entries = json.loads(fetch(
                f"/releases/{release['id']}/assets?per_page=100&page={page}"
            ))
            total += len(entries)
            for entry in entries:
                if entry["name"] == ARCHIVE:
                    asset = entry
                    break
                if entry["name"].lower().replace("-", "_") == ARCHIVE or entry.get("label") == ARCHIVE:
                    candidates.append(entry)
            if asset or len(entries) < 100:
                break
            page += 1
        if asset is None and len(candidates) == 1:
            asset = candidates[0]

    if asset:
        print("Downloading the v1 release attachment.")
        data = fetch(f"/releases/assets/{asset['id']}", "application/octet-stream")
    else:
        # A file in the tagged source tree is not a release attachment.
        data = fetch(f"/contents/{ARCHIVE}?ref=v1",
                     "application/vnd.github.raw+json", optional=True)
        if data is None:
            raise ValueError(
                f"GitHub listed {total} attachments on v1, with no unique match for "
                f"{ARCHIVE}. The file was also unavailable at the root of tag v1. "
                "Check CI_ROMS_REPO and the attachment filename on the published release."
            )
        print("Using the archive from the root of tag v1.")
    if len(data) > MAX_ARCHIVE:
        raise ValueError("ROM ZIP exceeds 16 MiB.")
    return data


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
