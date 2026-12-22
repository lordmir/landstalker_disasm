"""Offline checks for the private GitHub release lookup."""

import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import ci_assets


class DownloadTests(unittest.TestCase):
    def download(self, *responses):
        def response(value):
            if isinstance(value, HTTPError):
                return value
            return io.BytesIO(value if isinstance(value, bytes) else json.dumps(value).encode())

        with patch.object(ci_assets, "urlopen", side_effect=list(map(response, responses))) as mock:
            result = ci_assets.download("owner/repo", "test-token")
        self.assertEqual(result, b"archive")
        for call in mock.call_args_list:
            request = call.args[0]
            self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
            self.assertNotIn("Authorization", request.headers)
        return mock.call_args.args[0]

    def test_direct_attachment(self):
        release = {"id": 7, "assets": [{"id": 9, "name": ci_assets.ARCHIVE}]}
        request = self.download(release, b"archive")
        self.assertTrue(request.full_url.endswith("/releases/assets/9"))
        self.assertEqual(request.get_header("Accept"), "application/octet-stream")

    def test_paginated_exact_match_wins(self):
        first = [{"id": 1, "name": "Landstalker-ROMs.zip"}] * 100
        second = [{"id": 2, "name": ci_assets.ARCHIVE}]
        request = self.download({"id": 7, "assets": []}, first, second, b"archive")
        self.assertTrue(request.full_url.endswith("/releases/assets/2"))

    def test_alternate_attachment_names(self):
        for entry in ({"name": "Landstalker-ROMs.ZIP"},
                      {"name": "archive.zip", "label": ci_assets.ARCHIVE}):
            request = self.download({"id": 7, "assets": []}, [dict(entry, id=3)], b"archive")
            self.assertTrue(request.full_url.endswith("/releases/assets/3"))

    def test_tagged_file(self):
        request = self.download({"id": 7, "assets": []}, [], b"archive")
        self.assertTrue(request.full_url.endswith("/contents/landstalker_roms.zip?ref=v1"))
        self.assertEqual(request.get_header("Accept"), "application/vnd.github.raw+json")

    def test_missing_archive(self):
        with self.assertRaisesRegex(ValueError, "listed 0 attachments"):
            self.download({"id": 7, "assets": []}, [], HTTPError("", 404, "", {}, None))


if __name__ == "__main__":
    unittest.main()
