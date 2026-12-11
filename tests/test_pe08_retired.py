"""PE-08 — A requirement absent from the latest extract shows retired?."""

from __future__ import annotations

import re
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from common.jsonio import write_json
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from requirements.extract.pipeline import draft_pack

_NIS_URL = "https://publications.europa.eu/resource/celex/32022L2555"
_SENTENCE = "can no longer be found in the legal text"


def _get(url: str) -> str:
    with urllib.request.urlopen(url) as response:
        return response.read().decode()


def _serve(root: Path):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def _requirement(requirement_id: str, locator: str, text: str) -> dict:
    return {
        "id": requirement_id,
        "pack_id": "kept-nis",
        "namespace": "RISE/Kept NIS",
        "source": {
            "framework": "EU",
            "instrument": "NIS2",
            "identifier": "CELEX:32022L2555",
            "language": "en",
            "url": _NIS_URL,
        },
        "references": [{"nr": 1, "locator": locator, "law_text": text}],
    }


def _pack_json() -> dict:
    return {
        "id": "kept-nis",
        "name": "Kept NIS",
        "version": "0.1.0",
        "namespace": "RISE/Kept NIS",
        "source": {"framework": "EU", "instrument": "NIS2", "url": _NIS_URL},
    }


def _row(page: str, requirement_id: str) -> str:
    rows = re.findall(r"<tr>.*?</tr>", page, re.S)
    matches = [row for row in rows if requirement_id in row]
    if len(matches) != 1:
        raise AssertionError(f"expected one row for {requirement_id}, found {len(matches)}")
    return matches[0]


def _changes_cell(row: str) -> str:
    cells = re.findall(r"<td\b[^>]*>.*?</td>", row, re.S)
    if not cells:
        raise AssertionError("requirement row has no cells")
    return cells[-1]


def _retired_button(cell: str) -> str:
    buttons = re.findall(r"<button\b[^>]*>.*?</button>", cell, re.S)
    matches = [
        button
        for button in buttons
        if ">retired?</button>" in button and 'type="button"' in button
    ]
    if len(matches) != 1:
        raise AssertionError(f"expected one retired? button, found {len(matches)}")
    return matches[0]


def _retired_dialog(page: str, button: str) -> str:
    dialogs = re.findall(r"<dialog\b.*?</dialog>", page, re.S)
    named = re.search(r'commandfor="([^"]+)"', button)
    show = re.search(r'command="show-modal"', button)
    if named and show:
        dialog_id = named.group(1)
        matches = [dialog for dialog in dialogs if f'id="{dialog_id}"' in dialog]
    else:
        button_id = re.search(r'\bid="([^"]+)"', button)
        scripts = "".join(re.findall(r"<script\b[^>]*>.*?</script>", page, re.S))
        if button_id is None or "showModal" not in scripts or button_id.group(1) not in scripts:
            raise AssertionError("retired? button does not open a dialog")
        matches = [dialog for dialog in dialogs if _SENTENCE in dialog]
    if len(matches) != 1:
        raise AssertionError(f"expected one retired dialog, found {len(matches)}")
    return matches[0]


class RetiredRequirementTest(unittest.TestCase):
    """PE8-R02. A requirement in the Pack and absent from the extract shows retired?."""

    def _workspace(self, tmp: str, *, extra_extract: dict | None) -> tuple[Path, Path, Path]:
        root = Path(tmp)
        repo = root / "product"
        version = draft_pack()["version"]
        pack = repo / "curbpack" / "packs" / "kept-nis" / version
        pack.mkdir(parents=True)
        write_json(repo / "curbpack.json", created_curbpack(packs=["kept-nis"]))
        write_json(pack / "pack.json", _pack_json())
        requirement = pack / "NIS-ART1.json"
        same = _requirement("NIS-SAME", "Art.1", "This sentence is in the Pack and the extract.")
        write_json(
            requirement,
            _requirement("NIS-ART1", "Art.1", "This Directive lays down measures."),
        )
        write_json(pack / "NIS-SAME.json", same)
        write_json(
            pack / "NIS-ART2.json",
            _requirement("NIS-ART2", "Art.2", "This article is outside the listed section."),
        )
        slot = repo / ".curbpack" / "extract" / "kept-nis" / "Art.1"
        slot.mkdir(parents=True)
        write_json(slot / "pack.json", _pack_json())
        (slot / "extracted-at.txt").write_text("2026-12-11T00:00:00Z\n", encoding="utf-8")
        write_json(slot / "NIS-SAME.json", same)
        if extra_extract is not None:
            write_json(slot / "NIS-ART9.json", extra_extract)
        save_repos(root, add_repo(root, load_repos(root), name="Fixture product", path=str(repo)))
        set_open_repo(root, "fixture-product")
        return root, requirement, slot

    def test_kept_only_extract_shows_retired_and_leaves_the_file(self):
        """The Changes cell is retired? when the extract has no new requirement.

        Close does not submit, and opening the page leaves the file beside pack.json.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root, requirement, _slot = self._workspace(tmp, extra_extract=None)
            before = requirement.read_bytes()
            httpd, base = _serve(root)
            try:
                page = _get(
                    base + "/requirements/copy?pack=kept-nis&repo=fixture-product&section=Art.1"
                )
                self.assertEqual(requirement.read_bytes(), before)
                row = _row(page, "NIS-ART1")
                button = _retired_button(_changes_cell(row))
                same = _row(page, "NIS-SAME")
                self.assertNotIn("retired?", _changes_cell(same))
                self.assertNotIn("/requirements/compare/form", same)
                self.assertNotIn("NIS-ART2", page)
                self.assertIn("<th>Changes</th>", page)
                self.assertNotIn("/requirements/compare/form", row)
                dialog = _retired_dialog(page, button)
                self.assertIn(_SENTENCE, dialog)
                self.assertRegex(dialog, r'<button\b[^>]*type="button"[^>]*>Close</button>')
                self.assertNotIn("<form", dialog)
                self.assertNotIn(">New</a>", page)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_retired_does_not_open_the_compare_form(self):
        """A requirement only in the extract stays New. The kept row does not open the compare form."""
        with tempfile.TemporaryDirectory() as tmp:
            extra = _requirement("NIS-ART9", "Art.9", "A new sentence from the legal text.")
            root, requirement, _slot = self._workspace(tmp, extra_extract=extra)
            before = requirement.read_bytes()
            httpd, base = _serve(root)
            try:
                page = _get(
                    base + "/requirements/copy?pack=kept-nis&repo=fixture-product&section=Art.1"
                )
                self.assertEqual(requirement.read_bytes(), before)
                kept = _row(page, "NIS-ART1")
                fresh = _row(page, "NIS-ART9")
                same = _row(page, "NIS-SAME")
                _retired_button(_changes_cell(kept))
                self.assertNotIn("retired?", _changes_cell(same))
                self.assertNotIn("/requirements/compare/form", same)
                self.assertNotIn("retired?", fresh)
                self.assertNotIn("/requirements/compare/form", kept)
                self.assertNotIn("NIS-ART2", page)
                self.assertIn(">New</a>", fresh)
                self.assertIn("/requirements/compare/form", fresh)
            finally:
                httpd.shutdown()
                httpd.server_close()
