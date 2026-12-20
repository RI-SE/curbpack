"""REL-02: before replacement, installation.status is updating to the target tag."""
from __future__ import annotations

import json
import unittest

import tests.test_installers as installer_tests


_PREVIOUS_TAG = "previous-release"
_PREVIOUS_PUBLISHED = "2026-12-01T00:00:00Z"
_TARGET_TAG = "test-release"
_UPDATING = f"updating to {_TARGET_TAG}"


class Rel02InstallationStatusTest(unittest.TestCase):
    def setUp(self):
        self.installer = installer_tests.InstallerTest(
            "test_studio_installs_both_programs_with_stable_names_on_each_unix_host"
        )
        self.installer.setUp()
        self.addCleanup(self.installer.doCleanups)
        self.snapshot = self.installer.root / "status-at-replace.json"
        self.installer.env["STATUS_SNAPSHOT"] = self.snapshot.as_posix()

    def _existing_user(self, *, status: str | None = "OK") -> dict:
        document = dict(installer_tests._EXISTING_USER)
        document["format_version"] = 1
        installation = {
            "tag": _PREVIOUS_TAG,
            "published_at": _PREVIOUS_PUBLISHED,
            "directory": self.installer.destination.as_posix(),
            "programs": ["curbpack-studio", "curbcheck"],
        }
        if status is not None:
            installation["status"] = status
        document["installation"] = installation
        return document

    def _wrap_mv(self, *, fail_curbcheck: bool = False) -> None:
        fail = (
            'case "$dest" in */curbcheck) echo "mv failed for curbcheck" >&2; exit 1 ;; esac\n'
            if fail_curbcheck
            else ""
        )
        mover = self.installer.root / "commands" / "mv"
        mover.write_bytes(
            (
                "#!/bin/sh\n"
                'for dest; do :; done\n'
                'case "$dest" in\n'
                '  */curbpack-studio|*/curbcheck)\n'
                '    if [ ! -f "$STATUS_SNAPSHOT" ] && [ -f "$HOME/.curbpack/curbpack-studio.json" ]; then\n'
                '      cp "$HOME/.curbpack/curbpack-studio.json" "$STATUS_SNAPSHOT"\n'
                "    fi\n"
                "    ;;\n"
                "esac\n"
                f"{fail}"
                'exec /bin/mv "$@"\n'
            ).encode()
        )
        mover.chmod(0o755)

    def _snapshot_document(self) -> dict:
        self.assertTrue(self.snapshot.is_file(), "the user file was not read at the first replacement")
        return json.loads(self.snapshot.read_text(encoding="utf-8"))

    def test_rel02_r02_status_is_updating_before_the_first_replacement(self):
        """REL-02 R2: before a program is replaced, installation.status is updating to U."""
        path = self.installer.write_user_file(self._existing_user())
        before_settings = json.loads(path.read_text(encoding="utf-8"))
        self._wrap_mv()
        result = self.installer.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = self._snapshot_document()
        self.assertEqual(snapshot["installation"]["status"], _UPDATING)
        self.assertEqual(snapshot["installation"]["tag"], _PREVIOUS_TAG)
        self.assertEqual(snapshot["installation"]["published_at"], _PREVIOUS_PUBLISHED)
        self.assertEqual(snapshot["bind"], before_settings["bind"])
        self.assertEqual(snapshot["model"], before_settings["model"])
        self.assertEqual(snapshot["prompts"], before_settings["prompts"])
        self.assertEqual(snapshot["paths"], before_settings["paths"])
        self.assertEqual(snapshot["researcher_mode"], before_settings["researcher_mode"])
        self.assertEqual(snapshot["releases"], before_settings["releases"])
        written = self.installer.read_user_file()
        self.assertEqual(written["installation"]["tag"], _TARGET_TAG)
        self.assertEqual(written["installation"]["status"], "OK")

    def test_rel02_r02_first_install_writes_updating_before_replacement(self):
        """REL-02 R2: a first install writes updating to the target tag before replacement."""
        self.assertFalse(self.installer.user_file().exists())
        self._wrap_mv()
        result = self.installer.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = self._snapshot_document()
        self.assertEqual(snapshot["installation"]["status"], _UPDATING)
        written = self.installer.read_user_file()
        self.assertEqual(written["installation"]["status"], "OK")
        self.assertEqual(written["installation"]["tag"], _TARGET_TAG)

    def test_rel02_r08_failure_after_replacement_leaves_updating_status(self):
        """REL-02 R8: after a program file was replaced, status is updating to U and the old tag stays."""
        self.installer.write_user_file(self._existing_user())
        self._wrap_mv(fail_curbcheck=True)
        result = self.installer.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            (self.installer.destination / "curbpack-studio").read_bytes(),
            b"new curbpack-studio-linux-x64",
        )
        written = self.installer.read_user_file()
        self.assertEqual(written["installation"]["tag"], _PREVIOUS_TAG)
        self.assertEqual(written["installation"]["published_at"], _PREVIOUS_PUBLISHED)
        self.assertEqual(written["installation"]["status"], _UPDATING)

    def test_rel02_r08_checksum_failure_leaves_the_user_file_unchanged(self):
        """REL-02 R8: a checksum failure replaces no program and leaves the user file as it was."""
        path = self.installer.write_user_file(self._existing_user())
        before = path.read_bytes()
        (self.installer.release / "curbcheck-linux-x64").write_bytes(b"tampered")
        result = self.installer.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual((self.installer.destination / "curbpack-studio").read_bytes(), b"old studio")
        self.assertEqual((self.installer.destination / "curbcheck").read_bytes(), b"old checker")

    def test_rel02_r02_missing_published_at_leaves_the_user_file_unchanged(self):
        """REL-02 R2: updating is not written before published_at is accepted."""
        path = self.installer.write_user_file(self._existing_user())
        before = path.read_bytes()
        self.installer.env["PUBLISHED_AT"] = "missing"
        result = self.installer.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual((self.installer.destination / "curbpack-studio").read_bytes(), b"old studio")
        self.assertEqual((self.installer.destination / "curbcheck").read_bytes(), b"old checker")


if __name__ == "__main__":
    unittest.main()
