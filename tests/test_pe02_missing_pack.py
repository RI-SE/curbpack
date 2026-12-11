"""PE-02 — An unresolved pack id shows the id and missing."""

from __future__ import annotations

import re
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from common.jsonio import read_json, write_json
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos


def _get(url: str) -> str:
    with urllib.request.urlopen(url) as response:
        return response.read().decode()


def _serve(root: Path):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def _visible(row: str) -> str:
    return re.sub(r"<[^>]+>", " ", row)


def _row(page: str, pack_id: str) -> str:
    """The row for this id. data-document only finds the row; the id must also be visible."""
    rows = re.findall(r"<tr\b.*?</tr>", page, re.S)
    matches = [row for row in rows if f'data-document="{pack_id}"' in row]
    if len(matches) != 1:
        raise AssertionError(f"expected one row for {pack_id}, found {len(matches)}")
    return matches[0]


class MissingPackRowTest(unittest.TestCase):
    """The Still row of PE-02. Zero versions and two versions both show the id and missing."""

    def test_unresolved_ids_show_missing_and_stay_in_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "product"
            packs = repo / "curbpack" / "packs"
            ready = packs / "ready-pack" / "1.0.0"
            ready.mkdir(parents=True)
            for version in ("9.9.1", "9.9.2"):
                (packs / "split-pack" / version).mkdir(parents=True)
                write_json(
                    packs / "split-pack" / version / "pack.json",
                    {
                        "id": "split-pack",
                        "name": "Split",
                        "version": version,
                        "namespace": "RISE/Split",
                    },
                )
            write_json(
                ready / "pack.json",
                {
                    "id": "ready-pack",
                    "name": "Ready",
                    "version": "1.0.0",
                    "namespace": "RISE/Ready",
                },
            )
            document = created_curbpack(packs=["ghost-pack", "split-pack", "ready-pack"])
            write_json(repo / "curbpack.json", document)
            before = (repo / "curbpack.json").read_bytes()
            save_repos(root, add_repo(root, load_repos(root), name="Fixture product", path=str(repo)))
            set_open_repo(root, "fixture-product")
            httpd, base = _serve(root)
            try:
                page = _get(base + "/requirements?repo=fixture-product")
                self.assertEqual((repo / "curbpack.json").read_bytes(), before)
                self.assertEqual(read_json(repo / "curbpack.json")["packs"], document["packs"])
                for pack_id in ("ghost-pack", "split-pack"):
                    row = _row(page, pack_id)
                    cells = re.findall(r"<td\b[^>]*>.*?</td>", row, re.S)
                    self.assertGreaterEqual(len(cells), 1)
                    self.assertIn(pack_id, _visible(cells[0]))
                    text = _visible(row)
                    self.assertIn("missing", text.lower())
                    self.assertNotIn("manual", text.lower())
                    self.assertNotIn("Edit Sections", row)
                    self.assertNotIn("Edit Pack Source", row)
                    self.assertNotIn("Export", row)
                ready_row = _row(page, "ready-pack")
                self.assertIn("Edit Sections", ready_row)
                self.assertIn("Edit Pack Source", ready_row)
                self.assertIn("Export Pack", ready_row)
            finally:
                httpd.shutdown()
                httpd.server_close()
